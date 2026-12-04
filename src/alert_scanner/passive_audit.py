"""Fast, parallel, read-only passive exposure & security configuration auditor.

Runs lightweight concurrent HTTP GET/OPTIONS checks (with SPA catch-all
false-positive suppression) to detect universal web security misconfigurations
across Node/SPA, PHP, WordPress/CMS, Java/Spring, Python and Go applications:
  - INZ-001: Exposed Prometheus / telemetry metrics (/metrics)
  - INZ-002: Public directory listing with backup/sensitive files
  - INZ-003: Public directory listing (autoindex)
  - INZ-004: Publicly exposed Swagger / OpenAPI documentation
  - INZ-005: Exposed VCS / config / debug / manifest / backup files
  - INZ-006: Unauthenticated GraphQL introspection (/graphql)
  - INZ-007: Accessible paths explicitly disallowed in /robots.txt
  - INZ-008: Overly permissive cross-domain policy (CORS with credentials or wildcard crossdomain.xml)
  - INZ-009: Dangerous HTTP methods enabled (TRACE / TRACK via OPTIONS)
  - INZ-010: WordPress REST API unauthenticated user enumeration (/wp-json/wp/v2/users)
  - INZ-011: WordPress XML-RPC interface enabled (/xmlrpc.php)
  - INZ-012: Exposed CMS/server debug logs or version readme (/wp-content/debug.log, /error_log, /readme.html)
  - INZ-013: Unencrypted HTTP transport without HTTPS redirect (or missing HSTS on HTTPS)
  - INZ-014: Session/auth cookie missing HttpOnly or SameSite flags
  - INZ-015: Publicly exposed database administration panel (phpMyAdmin / Adminer)

Pure Python standard library, strictly read-only, parallelized (~0.5-1.5s).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
import re
import urllib.error
import urllib.request
from urllib.parse import urlsplit
from alert_scanner.domain import Confidence, Finding, Instance, Location, Severity

_USER_AGENT = "INZYNIER-Security-Audit/1.2"
_TIMEOUT = 3.0
_MAX_BODY = 65_536
_MAX_WORKERS = 10

_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "host.docker.internal", "0.0.0.0"}

_BACKUP_EXT_RE = re.compile(
    r'href=["\']([^"\']+\.(?:bak|backup|old|orig|sql|sqlite|db|kdbx|zip|tar\.gz|tgz|yml|yaml|env|log|key|pem|md))["\']',
    re.IGNORECASE,
)
_DIR_INDEX_RE = re.compile(
    r"<title>\s*(?:Index of|listing directory|Directory listing)|<ul[^>]+id=[\"']files[\"']",
    re.IGNORECASE,
)
_SESSION_COOKIE_RE = re.compile(
    r"(?:phpsessid|jsessionid|connect\.sid|session|sessid|wordpress_logged_in|auth|token|sid)",
    re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class _HttpResponse:
    url: str
    final_url: str
    status: int
    content_type: str
    body: str
    headers: dict[str, str]
    set_cookies: tuple[str, ...] = ()


def _normalize_probe_base(target: str) -> str:
    base = target.rstrip("/")
    return re.sub(
        r"^http(s?)://host\.docker\.internal",
        r"http\1://127.0.0.1",
        base,
        flags=re.IGNORECASE,
    )


def _fetch(
    url: str,
    *,
    method: str = "GET",
    data: bytes | None = None,
    content_type: str | None = None,
    extra_headers: dict[str, str] | None = None,
) -> _HttpResponse | None:
    headers = {"User-Agent": _USER_AGENT, "Accept": "*/*"}
    if content_type:
        headers["Content-Type"] = content_type
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            raw = resp.read(_MAX_BODY)
            ct = (resp.headers.get("Content-Type") or "").lower()
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            cookies = tuple(resp.headers.get_all("Set-Cookie") or ())
            return _HttpResponse(
                url=url,
                final_url=resp.geturl() or url,
                status=resp.status,
                content_type=ct,
                body=raw.decode("utf-8", errors="replace"),
                headers=hdrs,
                set_cookies=cookies,
            )
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read(_MAX_BODY)
        except Exception:
            raw = b""
        ct = (exc.headers.get("Content-Type") or "").lower() if exc.headers else ""
        hdrs = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        cookies = tuple(exc.headers.get_all("Set-Cookie") or ()) if exc.headers else ()
        return _HttpResponse(
            url=url,
            final_url=url,
            status=exc.code,
            content_type=ct,
            body=raw.decode("utf-8", errors="replace"),
            headers=hdrs,
            set_cookies=cookies,
        )
    except Exception:
        return None


def _is_spa_fallback(resp: _HttpResponse, fallback_sig: tuple[int, str] | None) -> bool:
    """Detect Angular/React catch-all index.html responses to avoid false positives."""
    if fallback_sig is None:
        return False
    fb_len, fb_head = fallback_sig
    if "text/html" not in resp.content_type:
        return False
    return resp.body[:200] == fb_head and abs(len(resp.body) - fb_len) < 120


def _make_finding(
    *,
    rule_id: str,
    name: str,
    severity: Severity,
    confidence: Confidence,
    uri: str,
    cwe_id: int,
    description: str,
    solution: str,
    evidence: str = "",
    method: str = "GET",
    param: str = "",
    extra_instances: list[Instance] | None = None,
) -> Finding:
    loc = Location(uri=uri, method=method, param=param)
    first = Instance(location=loc, evidence=evidence)
    instances = tuple([first, *(extra_instances or [])])
    return Finding(
        rule_id=rule_id,
        name=name,
        severity=severity,
        confidence=confidence,
        location=loc,
        cwe_id=cwe_id,
        occurrences=len(instances),
        description=description,
        solution=solution,
        evidence=evidence,
        instances=instances,
    )


_DIR_PATHS: tuple[str, ...] = (
    "/ftp",
    "/backup",
    "/backups",
    "/logs",
    "/support/logs",
    "/files",
    "/uploads",
    "/wp-content/uploads/",
)

_OPENAPI_PATHS: tuple[str, ...] = (
    "/api-docs",
    "/swagger-ui.html",
    "/swagger.json",
    "/openapi.json",
    "/v3/api-docs",
    "/v2/api-docs",
)

# (path, content_signature, severity, polish_title, cwe_id)
_SENSITIVE_FILES: tuple[tuple[str, str, Severity, str, int], ...] = (
    ("/.env", "APP_", Severity.HIGH, "Plik konfiguracyjny .env jest dostępny publicznie", 538),
    ("/.git/HEAD", "ref: refs/", Severity.HIGH, "Repozytorium Git (.git/HEAD) jest dostępne publicznie", 538),
    ("/wp-config.php.bak", "DB_PASSWORD", Severity.HIGH, "Kopia zapasowa wp-config.php jest dostępna publicznie", 538),
    ("/wp-config.php~", "DB_PASSWORD", Severity.HIGH, "Kopia zapasowa wp-config.php jest dostępna publicznie", 538),
    ("/wp-config.php.save", "DB_PASSWORD", Severity.HIGH, "Kopia zapasowa wp-config.php jest dostępna publicznie", 538),
    ("/phpinfo.php", "PHP Version", Severity.HIGH, "Strona diagnostyczna phpinfo() jest dostępna publicznie", 200),
    ("/info.php", "PHP Version", Severity.HIGH, "Strona diagnostyczna phpinfo() jest dostępna publicznie", 200),
    ("/actuator/env", '"propertySources"', Severity.HIGH, "Endpoint Spring Actuator /actuator/env jest dostępny publicznie", 200),
    ("/actuator/mappings", '"dispatcherServlets"', Severity.MEDIUM, "Endpoint Spring Actuator /actuator/mappings ujawnia trasy API", 200),
    ("/actuator", '"_links"', Severity.MEDIUM, "Panel diagnostyczny Spring Actuator jest dostępny publicznie", 200),
    ("/server-status", "Apache Server Status", Severity.MEDIUM, "Panel diagnostyczny Apache server-status jest dostępny publicznie", 200),
    ("/package.json", '"dependencies"', Severity.LOW, "Plik package.json ujawnia zależności aplikacji", 200),
    ("/composer.json", '"require"', Severity.LOW, "Plik composer.json ujawnia zależności PHP", 200),
    ("/debug/vars", '"cmdline"', Severity.MEDIUM, "Endpoint diagnostyczny Go (/debug/vars) jest dostępny publicznie", 200),
    (
        "/rest/admin/application-configuration",
        '"config"',
        Severity.MEDIUM,
        "Publicznie dostępna konfiguracja aplikacji (bez uwierzytelniania)",
        200,
    ),
)

_DEBUG_LOG_PATHS: tuple[str, ...] = (
    "/wp-content/debug.log",
    "/error_log",
    "/debug.log",
)

_DB_ADMIN_PATHS: tuple[tuple[str, str, str], ...] = (
    ("/phpmyadmin/", "phpmyadmin", "phpMyAdmin"),
    ("/pma/", "phpmyadmin", "phpMyAdmin"),
    ("/adminer.php", "adminer", "Adminer"),
)


def audit_target(target: str) -> list[Finding]:
    """Run concurrent read-only defensive exposure checks against `target`."""
    probe_base = _normalize_probe_base(target)
    display_base = target.rstrip("/")
    parsed_target = urlsplit(display_base)
    findings: list[Finding] = []

    # Collect all GET URLs to fetch in one parallel batch.
    get_paths: list[str] = [
        "/__inzynier_nonexistent_path_check__",
        "/",
        "/metrics",
        "/robots.txt",
        "/crossdomain.xml",
        "/wp-json/wp/v2/users",
        "/xmlrpc.php",
        "/readme.html",
        *_DIR_PATHS,
        *_OPENAPI_PATHS,
        *(p for p, *_ in _SENSITIVE_FILES),
        *_DEBUG_LOG_PATHS,
        *(p for p, *_ in _DB_ADMIN_PATHS),
    ]
    unique_paths = list(dict.fromkeys(get_paths))

    with ThreadPoolExecutor(max_workers=_MAX_WORKERS) as pool:
        get_futures = {path: pool.submit(_fetch, f"{probe_base}{path}") for path in unique_paths}
        gql_future = pool.submit(
            _fetch,
            f"{probe_base}/graphql",
            method="POST",
            data=json.dumps({"query": "{__schema{types{name}}}"}).encode("utf-8"),
            content_type="application/json",
        )
        opt_future = pool.submit(_fetch, f"{probe_base}/", method="OPTIONS")
        cors_future = pool.submit(
            _fetch,
            f"{probe_base}/",
            extra_headers={"Origin": "https://example.invalid"},
        )

        responses: dict[str, _HttpResponse | None] = {p: fut.result() for p, fut in get_futures.items()}
        gql_resp = gql_future.result()
        opt_resp = opt_future.result()
        cors_resp = cors_future.result()

    # 0. SPA catch-all signature on guaranteed-missing path.
    fallback_sig: tuple[int, str] | None = None
    missing = responses.get("/__inzynier_nonexistent_path_check__")
    if missing and missing.status == 200 and "text/html" in missing.content_type:
        fallback_sig = (len(missing.body), missing.body[:200])

    # 1. Exposed Prometheus / telemetry metrics (/metrics)
    metrics = responses.get("/metrics")
    if metrics and metrics.status == 200 and not _is_spa_fallback(metrics, fallback_sig):
        if "# HELP " in metrics.body and "# TYPE " in metrics.body:
            first_metric = next(
                (ln.strip() for ln in metrics.body.splitlines() if ln.startswith("# HELP ")),
                "# HELP / # TYPE Prometheus metrics",
            )
            findings.append(
                _make_finding(
                    rule_id="INZ-001",
                    name="Publicznie dostępne metryki serwera (Prometheus /metrics)",
                    severity=Severity.MEDIUM,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/metrics",
                    cwe_id=200,
                    description=(
                        "Endpoint /metrics udostępnia bez uwierzytelniania szczegółowe dane telemetryczne "
                        "serwera (zużycie pamięci, wersje runtime, statystyki żądań i błędów)."
                    ),
                    solution=(
                        "Ogranicz dostęp do endpointu /metrics wyłącznie do sieci wewnętrznej lub "
                        "zabezpiecz go uwierzytelnianiem po stronie serwera / reverse proxy."
                    ),
                    evidence=first_metric[:180],
                )
            )

    # 2. Public directory listings & exposed backup/sensitive files
    dir_instances: list[Instance] = []
    backup_instances: list[Instance] = []
    dir_evidence = ""
    backup_evidence = ""
    for path in _DIR_PATHS:
        resp = responses.get(path)
        if not resp or resp.status != 200 or _is_spa_fallback(resp, fallback_sig):
            continue
        if _DIR_INDEX_RE.search(resp.body):
            uri = f"{display_base}{path}"
            if not dir_evidence:
                dir_evidence = f"Publiczne listowanie katalogu pod {path}"
            dir_instances.append(Instance(Location(uri=uri, method="GET"), evidence=dir_evidence))
            matches = _BACKUP_EXT_RE.findall(resp.body)
            if matches:
                sample = ", ".join(matches[:5])
                if not backup_evidence:
                    backup_evidence = f"Widoczne pliki: {sample}"
                backup_instances.append(
                    Instance(Location(uri=uri, method="GET"), evidence=f"Pliki w katalogu: {sample}")
                )

    if backup_instances:
        findings.append(
            _make_finding(
                rule_id="INZ-002",
                name="Publicznie dostępne kopie zapasowe lub poufne pliki w katalogu",
                severity=Severity.HIGH,
                confidence=Confidence.HIGH,
                uri=backup_instances[0].location.uri,
                cwe_id=538,
                description=(
                    "W publicznie dostępnym katalogu widoczne są pliki kopii zapasowych, dokumenty lub "
                    "pliki konfiguracyjne, które nie powinny być udostępniane w internecie."
                ),
                solution=(
                    "Wyłącz listowanie katalogów na serwerze WWW, przenieś kopie zapasowe i pliki "
                    "robocze poza katalog publiczny oraz wprowadź kontrolę dostępu."
                ),
                evidence=backup_evidence[:180],
                extra_instances=backup_instances[1:],
            )
        )
    elif dir_instances:
        findings.append(
            _make_finding(
                rule_id="INZ-003",
                name="Włączone publiczne listowanie katalogu na serwerze",
                severity=Severity.MEDIUM,
                confidence=Confidence.HIGH,
                uri=dir_instances[0].location.uri,
                cwe_id=548,
                description="Serwer wyświetla pełną listę plików w katalogu zamiast blokować do niego dostęp.",
                solution="Wyłącz opcję autoindex / directory listing w konfiguracji serwera WWW.",
                evidence=dir_evidence[:180],
                extra_instances=dir_instances[1:],
            )
        )

    # 3. Exposed Swagger / OpenAPI documentation
    for path in _OPENAPI_PATHS:
        resp = responses.get(path)
        if not resp or resp.status != 200 or _is_spa_fallback(resp, fallback_sig):
            continue
        low = resp.body.lower()
        is_swagger = (
            "swagger-ui" in low
            or '"openapi"' in low
            or '"swagger"' in low
            or resp.body.lstrip().startswith(("openapi:", "swagger:"))
        )
        if is_swagger:
            findings.append(
                _make_finding(
                    rule_id="INZ-004",
                    name="Publicznie dostępna dokumentacja API (Swagger / OpenAPI)",
                    severity=Severity.LOW,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}{path}",
                    cwe_id=200,
                    description=(
                        "Dokumentacja techniczna API (Swagger/OpenAPI) jest dostępna publicznie bez "
                        "logowania, co ułatwia osobom z zewnątrz poznanie wszystkich punktów końcowych."
                    ),
                    solution=(
                        "Wyłącz publiczny dostęp do dokumentacji Swagger/OpenAPI w środowisku "
                        "produkcyjnym lub ogranicz ją do sieci wewnętrznej."
                    ),
                    evidence=f"Wykryto interfejs/specyfikację OpenAPI pod {path}",
                )
            )
            break

    # 4. Exposed sensitive VCS / config / debug / manifest / backup files
    for path, signature, sev, title, cwe_id in _SENSITIVE_FILES:
        resp = responses.get(path)
        if not resp or resp.status != 200 or _is_spa_fallback(resp, fallback_sig):
            continue
        matched = signature in resp.body or (
            path == "/.env" and bool(re.search(r"^[A-Z0-9_]{3,}=.+", resp.body, re.M))
        )
        if matched:
            findings.append(
                _make_finding(
                    rule_id="INZ-005",
                    name=title,
                    severity=sev,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}{path}",
                    cwe_id=cwe_id,
                    description=(
                        f"Zasób {path} zwraca wewnętrzne informacje konfiguracyjne lub techniczne bez "
                        "wymaganego uwierzytelniania."
                    ),
                    solution=(
                        f"Zablokuj publiczny dostęp do ścieżki {path} w konfiguracji serwera WWW "
                        "i wymagaj odpowiednich uprawnień administratora."
                    ),
                    evidence=f"HTTP 200 na {path} (dopasowano sygnaturę konfiguracji)",
                )
            )

    # 5. Unauthenticated GraphQL introspection
    if gql_resp and gql_resp.status == 200 and '"__schema"' in gql_resp.body:
        findings.append(
            _make_finding(
                rule_id="INZ-006",
                name="Włączona introspekcja API GraphQL bez uwierzytelniania",
                severity=Severity.MEDIUM,
                confidence=Confidence.HIGH,
                uri=f"{display_base}/graphql",
                method="POST",
                cwe_id=200,
                description=(
                    "Endpoint /graphql pozwala dowolnemu użytkownikowi pobrać pełny schemat typów, "
                    "zapytań i mutacji API za pomocą zapytania introspekcyjnego."
                ),
                solution="Wyłącz introspekcję GraphQL w środowisku produkcyjnym oraz wymagaj uwierzytelniania.",
                evidence='Odpowiedź zawiera "__schema" z definicją typów GraphQL',
            )
        )

    # 6. Exposed paths listed as Disallow in /robots.txt
    robots = responses.get("/robots.txt")
    if robots and robots.status == 200 and "disallow:" in robots.body.lower():
        disallowed_paths: list[str] = []
        for line in robots.body.splitlines():
            m = re.match(r"^\s*Disallow:\s*(/\S+)", line, re.IGNORECASE)
            if not m:
                continue
            dpath = m.group(1).strip()
            if dpath in ("/", "/*") or "*" in dpath or dpath in disallowed_paths:
                continue
            disallowed_paths.append(dpath)

        to_probe = [p for p in disallowed_paths[:10] if p not in responses]
        if to_probe:
            with ThreadPoolExecutor(max_workers=min(_MAX_WORKERS, len(to_probe))) as pool:
                extra_futs = {p: pool.submit(_fetch, f"{probe_base}{p}") for p in to_probe}
                for p, fut in extra_futs.items():
                    responses[p] = fut.result()

        exposed_disallowed: list[Instance] = []
        for dpath in disallowed_paths[:10]:
            dresp = responses.get(dpath)
            if dresp and dresp.status == 200 and not _is_spa_fallback(dresp, fallback_sig) and len(dresp.body.strip()) > 30:
                exposed_disallowed.append(
                    Instance(
                        Location(uri=f"{display_base}{dpath}", method="GET"),
                        evidence=f"Ścieżka ukryta w robots.txt ({dpath}) jest publicznie dostępna (HTTP 200)",
                    )
                )
        if exposed_disallowed:
            findings.append(
                _make_finding(
                    rule_id="INZ-007",
                    name="Ścieżki ukryte w robots.txt są dostępne publicznie",
                    severity=Severity.LOW,
                    confidence=Confidence.HIGH,
                    uri=exposed_disallowed[0].location.uri,
                    cwe_id=538,
                    description=(
                        "Plik robots.txt wymienia ścieżki wyłączone z indeksowania, które nadal są "
                        "publicznie dostępne bez logowania. robots.txt nie jest mechanizmem ochrony dostępu."
                    ),
                    solution=(
                        "Zabezpiecz wrażliwe katalogi uwierzytelnianiem po stronie serwera zamiast "
                        "polegać wyłącznie na wpisach Disallow w pliku robots.txt."
                    ),
                    evidence=exposed_disallowed[0].evidence,
                    extra_instances=exposed_disallowed[1:],
                )
            )

    # 7. Overly permissive CORS with credentials or wildcard crossdomain.xml
    if cors_resp:
        acao = (cors_resp.headers.get("access-control-allow-origin") or "").strip()
        acac = (cors_resp.headers.get("access-control-allow-credentials") or "").strip().lower()
        if acac == "true" and acao in ("*", "https://example.invalid"):
            findings.append(
                _make_finding(
                    rule_id="INZ-008",
                    name="Krytyczna konfiguracja CORS z poświadczeniami (Access-Control-Allow-Credentials)",
                    severity=Severity.HIGH,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/",
                    cwe_id=942,
                    description=(
                        "Serwer akceptuje żądania z dowolnej domeny (Origin) i jednocześnie zezwala na "
                        "przesyłanie ciasteczek sesyjnych (Access-Control-Allow-Credentials: true)."
                    ),
                    solution=(
                        "Ogranicz nagłówek Access-Control-Allow-Origin wyłącznie do jawnej listy zaufanych "
                        "domen i nie odbijaj niezweryfikowanego nagłówka Origin."
                    ),
                    evidence=f"Access-Control-Allow-Origin: {acao}; Access-Control-Allow-Credentials: true",
                )
            )
    xdom = responses.get("/crossdomain.xml")
    if xdom and xdom.status == 200 and not _is_spa_fallback(xdom, fallback_sig):
        if re.search(r'<allow-access-from[^>]+domain=["\']\*["\']', xdom.body, re.IGNORECASE):
            findings.append(
                _make_finding(
                    rule_id="INZ-008",
                    name='Zbyt szeroka polityka crossdomain.xml (domain="*")',
                    severity=Severity.MEDIUM,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/crossdomain.xml",
                    cwe_id=942,
                    description="Plik crossdomain.xml zezwala na dostęp z dowolnej domeny zewnętrznej.",
                    solution="Ogranicz wpisy w crossdomain.xml do zaufanych domen lub usuń zbędny plik.",
                    evidence='<allow-access-from domain="*"/>',
                )
            )

    # 8. Dangerous HTTP methods advertised in OPTIONS /
    if opt_resp and opt_resp.status in (200, 204):
        allow_hdr = opt_resp.headers.get("allow") or opt_resp.headers.get("access-control-allow-methods") or ""
        methods = {m.strip().upper() for m in allow_hdr.split(",") if m.strip()}
        if "TRACE" in methods or "TRACK" in methods:
            findings.append(
                _make_finding(
                    rule_id="INZ-009",
                    name="Włączona niebezpieczna metoda HTTP (TRACE/TRACK)",
                    severity=Severity.MEDIUM,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/",
                    method="OPTIONS",
                    cwe_id=693,
                    description="Serwer zezwala na metodę HTTP TRACE/TRACK, która może ułatwiać wyciek nagłówków sesji.",
                    solution="Wyłącz obsługę metod TRACE i TRACK w konfiguracji serwera WWW.",
                    evidence=f"Nagłówek Allow: {allow_hdr}",
                )
            )

    # 9. WordPress REST API unauthenticated user enumeration (/wp-json/wp/v2/users)
    wp_users = responses.get("/wp-json/wp/v2/users")
    if wp_users and wp_users.status == 200 and "json" in wp_users.content_type:
        try:
            users_data = json.loads(wp_users.body)
            if isinstance(users_data, list) and users_data and isinstance(users_data[0], dict) and "slug" in users_data[0]:
                slugs = ", ".join(str(u.get("slug", "")) for u in users_data[:5] if u.get("slug"))
                findings.append(
                    _make_finding(
                        rule_id="INZ-010",
                        name="Publiczne ujawnianie listy użytkowników WordPress (REST API)",
                        severity=Severity.MEDIUM,
                        confidence=Confidence.HIGH,
                        uri=f"{display_base}/wp-json/wp/v2/users",
                        cwe_id=200,
                        description=(
                            "Endpoint /wp-json/wp/v2/users zwraca bez logowania loginy (slugi) kont "
                            "użytkowników WordPress, co ułatwia ataki na panel logowania."
                        ),
                        solution=(
                            "Zablokuj dostęp niezalogowanych użytkowników do /wp-json/wp/v2/users "
                            "za pomocą filtru rest_endpoints lub wtyczki bezpieczeństwa."
                        ),
                        evidence=f"Ujawnione konta: {slugs}"[:180],
                    )
                )
        except Exception:
            pass

    # 10. WordPress XML-RPC interface enabled (/xmlrpc.php)
    xmlrpc = responses.get("/xmlrpc.php")
    if xmlrpc and xmlrpc.status in (200, 405) and "xml-rpc server accepts post requests only" in xmlrpc.body.lower():
        findings.append(
            _make_finding(
                rule_id="INZ-011",
                name="Aktywny interfejs WordPress XML-RPC (/xmlrpc.php)",
                severity=Severity.MEDIUM,
                confidence=Confidence.HIGH,
                uri=f"{display_base}/xmlrpc.php",
                cwe_id=16,
                description=(
                    "Interfejs /xmlrpc.php jest włączony i przyjmuje żądania POST, co poszerza "
                    "powierzchnię ataku (m.in. masowe próby logowania i nadużycia pingback)."
                ),
                solution="Zablokuj dostęp do /xmlrpc.php w konfiguracji serwera (.htaccess / Nginx), jeśli nie jest używany.",
                evidence="XML-RPC server accepts POST requests only.",
            )
        )

    # 11. Exposed debug logs or CMS version readme
    for log_path in _DEBUG_LOG_PATHS:
        lresp = responses.get(log_path)
        if not lresp or lresp.status != 200 or _is_spa_fallback(lresp, fallback_sig):
            continue
        if re.search(r"PHP (?:Notice|Warning|Fatal error|Deprecated)|Stack trace:", lresp.body):
            findings.append(
                _make_finding(
                    rule_id="INZ-012",
                    name="Publicznie dostępny plik dziennika błędów (debug.log / error_log)",
                    severity=Severity.MEDIUM,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}{log_path}",
                    cwe_id=532,
                    description=(
                        f"Plik {log_path} jest dostępny publicznie i zawiera komunikaty błędów oraz "
                        "ścieżki wewnętrzne serwera."
                    ),
                    solution=f"Usuń lub zablokuj publiczny dostęp do {log_path} i wyłącz WP_DEBUG_LOG na produkcji.",
                    evidence=f"Wykryto wpisy błędów PHP w {log_path}",
                )
            )
            break

    readme = responses.get("/readme.html")
    if readme and readme.status == 200 and not _is_spa_fallback(readme, fallback_sig):
        if "wordpress" in readme.body.lower() and re.search(r"version\s+\d+\.\d+", readme.body, re.IGNORECASE):
            findings.append(
                _make_finding(
                    rule_id="INZ-012",
                    name="Plik readme.html ujawnia wersję systemu WordPress",
                    severity=Severity.LOW,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/readme.html",
                    cwe_id=200,
                    description="Publiczny plik /readme.html ujawnia zainstalowaną wersję CMS WordPress.",
                    solution="Usuń plik /readme.html lub zablokuj dostęp do niego na serwerze WWW.",
                    evidence="Publiczny plik WordPress /readme.html z numerem wersji",
                )
            )

    # 12. Transport security check on root response (unencrypted HTTP or missing HSTS on HTTPS)
    root_resp = responses.get("/")
    if root_resp:
        host = (parsed_target.hostname or "").lower()
        final_scheme = urlsplit(root_resp.final_url).scheme.lower()
        if parsed_target.scheme.lower() == "http" and final_scheme == "http" and host not in _LOCAL_HOSTS:
            findings.append(
                _make_finding(
                    rule_id="INZ-013",
                    name="Strona dostępna po nieszyfrowanym HTTP (brak przekierowania na HTTPS)",
                    severity=Severity.MEDIUM,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/",
                    cwe_id=319,
                    description=(
                        "Połączenie HTTP ze stroną nie jest automatycznie przekierowywane na szyfrowane "
                        "połączenie HTTPS, co naraża ruch użytkowników na podsłuch w otwartych sieciach."
                    ),
                    solution="Skonfiguruj stałe przekierowanie 301 z HTTP na HTTPS oraz włącz nagłówek HSTS.",
                    evidence=f"Końcowy adres po żądaniu GET /: {root_resp.final_url}",
                )
            )
        elif final_scheme == "https" and "strict-transport-security" not in root_resp.headers:
            findings.append(
                _make_finding(
                    rule_id="INZ-013",
                    name="Brak nagłówka Strict-Transport-Security (HSTS) na połączeniu HTTPS",
                    severity=Severity.LOW,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/",
                    cwe_id=319,
                    description="Strona działa przez HTTPS, ale nie wysyła nagłówka HSTS wymuszającego szyfrowanie.",
                    solution="Dodaj nagłówek Strict-Transport-Security: max-age=31536000; includeSubDomains.",
                    evidence="Brak nagłówka Strict-Transport-Security w odpowiedzi HTTPS",
                )
            )

        # 13. Session/auth cookie security flags check
        weak_cookies: list[Instance] = []
        for raw_cookie in root_resp.set_cookies:
            cookie_name = raw_cookie.split("=", 1)[0].strip()
            if not _SESSION_COOKIE_RE.search(cookie_name):
                continue
            low_c = raw_cookie.lower()
            missing_flags = []
            if "httponly" not in low_c:
                missing_flags.append("HttpOnly")
            if "samesite" not in low_c:
                missing_flags.append("SameSite")
            if final_scheme == "https" and "secure" not in low_c:
                missing_flags.append("Secure")
            if missing_flags:
                weak_cookies.append(
                    Instance(
                        Location(uri=f"{display_base}/", method="GET", param=cookie_name),
                        evidence=f"Ciasteczko {cookie_name} bez flag: {', '.join(missing_flags)}",
                    )
                )
        if weak_cookies:
            findings.append(
                _make_finding(
                    rule_id="INZ-014",
                    name="Ciasteczko sesyjne bez wymaganych flag bezpieczeństwa",
                    severity=Severity.MEDIUM,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}/",
                    param=weak_cookies[0].location.param,
                    cwe_id=1004,
                    description=(
                        "Ciasteczko sesyjne lub uwierzytelniające zostało ustawione bez flag ochronnych "
                        "(HttpOnly, SameSite lub Secure), co zwiększa ryzyko jego przejęcia."
                    ),
                    solution="Ustaw flagi HttpOnly, SameSite=Lax (lub Strict) oraz Secure dla wszystkich ciasteczek sesyjnych.",
                    evidence=weak_cookies[0].evidence,
                    extra_instances=weak_cookies[1:],
                )
            )

    # 14. Publicly exposed database administration panels (phpMyAdmin / Adminer)
    for db_path, sig, label in _DB_ADMIN_PATHS:
        resp = responses.get(db_path)
        if not resp or resp.status != 200 or _is_spa_fallback(resp, fallback_sig):
            continue
        if sig in resp.body.lower() and ("<form" in resp.body.lower() or "<title>" in resp.body.lower()):
            findings.append(
                _make_finding(
                    rule_id="INZ-015",
                    name=f"Publicznie dostępny panel administracyjny bazy danych ({label})",
                    severity=Severity.MEDIUM,
                    confidence=Confidence.HIGH,
                    uri=f"{display_base}{db_path}",
                    cwe_id=200,
                    description=(
                        f"Panel zarządzania bazą danych ({label}) jest dostępny publicznie pod {db_path}, "
                        "co naraża bazę na próby nieautoryzowanego logowania."
                    ),
                    solution=f"Ogranicz dostęp do {db_path} wyłącznie do VPN / zaufanych adresów IP lub usuń panel z serwera produkcyjnego.",
                    evidence=f"Wykryto interfejs {label} pod {db_path}",
                )
            )
            break

    return findings


def merge_findings(zap_findings: list[Finding], audit_findings: list[Finding]) -> list[Finding]:
    """Append passive audit findings without duplicating already-detected rule/URI pairs."""
    seen = {(f.rule_id, f.location.uri) for f in zap_findings}
    merged = list(zap_findings)
    for finding in audit_findings:
        key = (finding.rule_id, finding.location.uri)
        if key not in seen:
            seen.add(key)
            merged.append(finding)
    return merged
