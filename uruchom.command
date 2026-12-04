#!/bin/zsh
# Dwuklik uruchamia Dockera z samym silnikiem skanowania (opcjonalnie --testowe dla aplikacji treningowych) oraz panel w przeglądarce.
cd "$(dirname "$0")"

# Dopisz standardowe ścieżki Dockera i narzędzi na macOS (często brak ich przy uruchomieniu z Findera)
export PATH="$HOME/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"

START_DEMO=0
if [ "$1" = "--testowe" ] || [ "$1" = "--demo" ]; then
  START_DEMO=1
fi

echo "[1/3] Sprawdzanie Dockera..."
DOCKER_BIN="$(command -v docker 2>/dev/null || true)"
if [ -z "$DOCKER_BIN" ]; then
  for candidate in "$HOME/.docker/bin/docker" "/Applications/Docker.app/Contents/Resources/bin/docker" "$HOME/Applications/Docker.app/Contents/Resources/bin/docker" "/opt/homebrew/bin/docker" "/usr/local/bin/docker"; do
    if [ -x "$candidate" ]; then
      DOCKER_BIN="$candidate"
      break
    fi
  done
fi

if [ -n "$DOCKER_BIN" ]; then
  if ! "$DOCKER_BIN" info >/dev/null 2>&1; then
    if [ -d "/Applications/Docker.app" ] || [ -d "$HOME/Applications/Docker.app" ]; then
      echo "Uruchamianie Docker Desktop..."
      open -a Docker
      echo "Oczekiwanie na uruchomienie silnika Docker..."
      tries=0
      while ! "$DOCKER_BIN" info >/dev/null 2>&1; do
        tries=$((tries + 1))
        if [ "$tries" -ge 45 ]; then
          echo "[OSTRZEŻENIE] Docker nie uruchomił się w oczekiwanym czasie. Kontynuuję uruchomienie panelu..."
          break
        fi
        sleep 2
      done
    else
      echo "[OSTRZEŻENIE] Docker nie działa i nie znaleziono Docker.app."
    fi
  fi

  if "$DOCKER_BIN" info >/dev/null 2>&1; then
    echo "[2/3] Sprawdzanie obrazu silnika skanującego..."
    if ! "$DOCKER_BIN" image inspect ghcr.io/zaproxy/zaproxy:stable >/dev/null 2>&1; then
      echo "Pobieranie obrazu silnika skanującego..."
      "$DOCKER_BIN" pull ghcr.io/zaproxy/zaproxy:stable
    else
      echo "Obraz silnika skanującego jest gotowy."
    fi

    if [ "$START_DEMO" -eq 0 ] && [ -f "docker-compose.yml" ]; then
      DEMO_READY=1
      for demo_img in bkimminich/juice-shop:latest ghcr.io/digininja/dvwa:latest webgoat/webgoat:latest raesene/bwapp:latest; do
        if ! "$DOCKER_BIN" image inspect "$demo_img" >/dev/null 2>&1; then
          DEMO_READY=0
          break
        fi
      done
      if [ "$DEMO_READY" -eq 1 ]; then
        echo "Aplikacje testowe są już pobrane."
      else
        printf "Czy pobrać/uruchomić też testowe aplikacje (Juice Shop, DVWA, WebGoat, bWAPP)? [t/N - domyślnie N za 20s]: "
        read -t 20 -k 1 ans || true
        echo ""
        if [ "$ans" = "t" ] || [ "$ans" = "T" ]; then
          START_DEMO=1
        fi
      fi
    fi

    if [ "$START_DEMO" -eq 1 ] && [ -f "docker-compose.yml" ]; then
      echo "Uruchamianie dodatkowych aplikacji testowych (docker compose up -d)..."
      "$DOCKER_BIN" compose up -d
    fi
  fi
else
  echo "[OSTRZEŻENIE] Nie znaleziono polecenia 'docker'. Skanowanie na żywo nie będzie dostępne."
fi

echo "[3/3] Uruchamianie panelu aplikacji..."
if [ -x .venv/bin/python ]; then
  exec .venv/bin/python run.py
fi
if command -v uv >/dev/null 2>&1; then
  exec uv run --python 3.12 python run.py
fi
exec python3 run.py
