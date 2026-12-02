"""Strona panelu WWW dla aplikacji AgentGuard.

Projekt i implementacja systemu analizy bezpieczeństwa aplikacji internetowych
z wykorzystaniem architektury wieloagentowej.
"""

PAGE = r"""<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgentGuard — Projekt i implementacja systemu analizy bezpieczeństwa aplikacji internetowych z wykorzystaniem architektury wieloagentowej.</title>
<style>
:root{
  --canvas:#edf0f5;
  --surface:#ffffff;
  --surface-alt:#f8f9fc;
  --titlebar:#fbfcfd;
  --sidebar:#f7f8fa;
  --fg:#14171f;
  --muted:#848b99;
  --muted-strong:#525969;
  --line:#eceef3;
  --line-strong:#dcdfe7;
  --blue:#0a6cf0;
  --blue-hover:#0859c9;
  --blue-soft:#eaf2ff;
  --red:#e02d30;
  --red-text:#c92427;
  --red-bg:#fdecec;
  --orange:#ee8322;
  --orange-text:#be5606;
  --orange-bg:#fef0e2;
  --yellow:#dfb319;
  --yellow-text:#8a6807;
  --yellow-bg:#fbf3cf;
  --green:#1fa049;
  --green-text:#1b7e3c;
  --green-bg:#eaf7ee;
  --green-line:#d3eedb;
  --bar:#e4eefc;
  --row-hover:#fafbfd;
  --dot:#d7dbe3;
}
html[data-theme="dark"]{
  color-scheme:dark;
  --canvas:#0a0d14;
  --surface:#141822;
  --surface-alt:#1a202d;
  --titlebar:#11151f;
  --sidebar:#10141d;
  --fg:#eef1f7;
  --muted:#8b94a8;
  --muted-strong:#b8c0d2;
  --line:#242b3a;
  --line-strong:#313a4d;
  --blue:#3b8bff;
  --blue-hover:#5c9eff;
  --blue-soft:rgba(59,139,255,.16);
  --red:#ff5d60;
  --red-text:#ff7a7d;
  --red-bg:rgba(224,45,48,.16);
  --orange:#ffa043;
  --orange-text:#ffb266;
  --orange-bg:rgba(238,131,34,.16);
  --yellow:#ecc84b;
  --yellow-text:#f0d264;
  --yellow-bg:rgba(223,179,25,.16);
  --green:#39c765;
  --green-text:#55d67d;
  --green-bg:rgba(31,160,73,.15);
  --green-line:rgba(57,199,101,.32);
  --bar:#25334f;
  --row-hover:#1a202d;
  --dot:#323a4c;
}
*{box-sizing:border-box}
button,input,select,textarea{font-family:inherit;font-size:inherit;line-height:inherit}
html,body{height:100%}
body{
  margin:0;
  padding:22px 24px;
  font:14px/1.5 -apple-system,BlinkMacSystemFont,"SF Pro Text","Inter","Segoe UI",Roboto,sans-serif;
  background:var(--canvas);
  color:var(--fg);
  -webkit-font-smoothing:antialiased;
  text-rendering:optimizeLegibility;
  transition:background .18s,color .18s;
}

/* Okno aplikacji */
.shell{
  max-width:1260px;
  min-height:calc(100vh - 44px);
  margin:0 auto;
  background:var(--surface);
  border:1px solid var(--line-strong);
  border-radius:16px;
  box-shadow:0 24px 64px rgba(15,23,42,.11),0 2px 8px rgba(15,23,42,.05);
  overflow:hidden;
  display:flex;
  flex-direction:column;
}
html[data-theme="dark"] .shell{
  box-shadow:0 28px 72px rgba(0,0,0,.55),0 2px 10px rgba(0,0,0,.35);
}

/* Pasek okna */
.titlebar{
  height:44px;
  background:var(--titlebar);
  border-bottom:1px solid var(--line);
  display:flex;
  align-items:center;
  justify-content:center;
  position:relative;
  flex:none;
}
.dots{position:absolute;left:18px;display:flex;gap:8px}
.dots i{width:11px;height:11px;border-radius:50%;background:var(--dot);display:block}
.titlebar-url{font-size:12.5px;color:var(--muted);font-weight:500;letter-spacing:.005em}

/* Główny układ: pasek boczny + treść */
.workspace{display:flex;flex:1;min-height:0}
aside{
  width:248px;
  padding:20px 14px 16px;
  background:var(--sidebar);
  border-right:1px solid var(--line);
  flex:none;
  display:flex;
  flex-direction:column;
}
.brand{
  padding:2px 10px 18px;
  margin-bottom:8px;
  border-bottom:1px solid var(--line);
  cursor:pointer;
}
.brand-row{
  display:flex;
  align-items:center;
  gap:9px;
  font-weight:750;
  font-size:17px;
  letter-spacing:-.02em;
  color:var(--fg);
}
.brand-row svg{width:21px;height:21px;color:var(--blue);flex:none}
.brand-full{
  margin-top:6px;
  font-size:11px;
  line-height:1.38;
  color:var(--muted);
  font-weight:450;
}
nav{display:flex;flex-direction:column;gap:4px}
nav a{
  display:flex;
  align-items:center;
  gap:11px;
  padding:10px 12px;
  border-radius:10px;
  color:#5b6270;
  text-decoration:none;
  font-weight:500;
  font-size:14px;
  cursor:pointer;
  transition:background .12s,color .12s;
  user-select:none;
}
nav a svg{width:18px;height:18px;color:#7a8190;flex:none;transition:color .12s}
nav a:hover{background:rgba(15,23,42,.045);color:var(--fg)}
nav a.on{
  background:#fff;
  color:var(--fg);
  font-weight:600;
  box-shadow:0 1px 3px rgba(15,23,42,.06),0 0 0 1px rgba(15,23,42,.045);
}
nav a.on svg{color:var(--blue)}
.nav-count{
  margin-left:auto;
  font-size:11.5px;
  font-weight:650;
  padding:1px 7px;
  border-radius:999px;
  background:var(--red-bg);
  color:var(--red-text);
}
.nav-count.zero{background:#edf0f5;color:var(--muted)}
.nav-spacer{flex:1}
.nav-hint{
  margin-top:16px;
  padding:10px 12px;
  border-radius:10px;
  background:var(--surface-alt);
  border:1px solid var(--line);
  font-size:11.5px;
  line-height:1.45;
  color:var(--muted-strong);
}
.nav-hint b{display:block;color:var(--fg);font-size:12px;margin-bottom:2px}

main{flex:1;min-width:0;background:var(--surface);display:flex;flex-direction:column}

/* Nagłówek widoku */
header{
  padding:22px 32px 16px;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:16px;
  flex-wrap:wrap;
  border-bottom:1px solid transparent;
}
header.bordered{border-bottom-color:var(--line);padding-bottom:18px}
.head-left{min-width:0}
header h1{font-size:18px;font-weight:700;letter-spacing:-.015em;margin:0;color:var(--fg)}
.sub{color:var(--muted);font-size:12.5px;margin-top:3px}
.head-actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}

/* Przyciski */
.btn{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  gap:8px;
  background:var(--blue);
  color:#fff;
  border:1px solid var(--blue);
  border-radius:999px;
  padding:9px 18px;
  font:inherit;
  font-weight:600;
  font-size:13.5px;
  cursor:pointer;
  transition:background .15s,border-color .15s,transform .08s;
  white-space:nowrap;
  text-decoration:none;
}
.btn svg{width:15px;height:15px;flex:none}
.btn:hover{background:var(--blue-hover);border-color:var(--blue-hover)}
.btn:active{transform:scale(.99)}
.btn:disabled{opacity:.55;cursor:default}
.btn.warn{background:#d95f08;border-color:#d95f08}
.btn.warn:hover{background:#bc5004;border-color:#bc5004}
.btn.danger{background:#d1292c;border-color:#d1292c}
.btn.danger:hover{background:#b41f22;border-color:#b41f22}
.btn.ghost{
  background:var(--surface);
  color:var(--fg);
  border-color:var(--line-strong);
  font-weight:500;
}
.btn.ghost:hover{background:var(--surface-alt);border-color:#c6cbd6}
.btn.sm{padding:6px 13px;font-size:12.5px}
.btn.del{
  background:var(--surface);
  color:var(--red-text);
  border:1px solid #f2c4c5;
  border-radius:999px;
  padding:5px 12px;
  font-size:12px;
  font-weight:600;
}
.btn.del:hover{background:var(--red-bg)}
.btn-wrap{
  white-space:normal;
  text-align:center;
  line-height:1.4;
  padding:12px 22px;
  border-radius:12px;
  width:100%;
  max-width:100%;
  overflow-wrap:break-word;
}

/* Pasek komunikatów */
.msg{
  margin:0 32px 14px;
  padding:11px 15px;
  border-radius:11px;
  font-size:13px;
  display:none;
  align-items:center;
  gap:9px;
}
.msg.show{display:flex}
.msg.info{background:#eaf2ff;color:#0b4fb3;border:1px solid #cfe1fe}
.msg.err{background:var(--red-bg);color:#a31d20;border:1px solid #f5c6c6}
.msg.ok{background:var(--green-bg);color:var(--green-text);border:1px solid var(--green-line)}
.spin{
  display:inline-block;width:13px;height:13px;
  border:2px solid rgba(11,79,179,.28);border-top-color:#0b4fb3;
  border-radius:50%;animation:spin 1s linear infinite;flex:none;
}
@keyframes spin{to{transform:rotate(360deg)}}

/* Główna sekcja treści */
section#view{padding:8px 32px 32px;flex:1;min-width:0}

/* Karty KPI (Pulpit) */
.cards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.card{
  background:var(--surface);
  border:1px solid var(--line);
  border-radius:14px;
  padding:18px 20px;
  min-height:132px;
  min-width:0;
  display:flex;
  flex-direction:column;
  overflow:hidden;
}
.card h4{
  margin:0 0 12px;
  font-size:11px;
  letter-spacing:.07em;
  text-transform:uppercase;
  color:var(--muted);
  font-weight:600;
}
.big{font-size:34px;font-weight:700;line-height:1.05;letter-spacing:-.02em}
.card-sub{color:var(--muted);font-size:12.5px;margin-top:8px;line-height:1.4;overflow-wrap:break-word}
.risk{display:flex;gap:14px;align-items:center;margin-top:2px;min-width:0}
.risk > div{min-width:0}
.ring{
  width:62px;height:62px;border-radius:50%;
  display:grid;place-items:center;font-weight:700;font-size:20px;
  position:relative;flex:none;
}
.ring::after{content:"";position:absolute;inset:8px;background:var(--surface);border-radius:50%}
.ring span{position:relative;z-index:1;color:var(--fg)}
.risk-lvl{font-size:18px;font-weight:700;line-height:1.2;color:var(--fg);overflow-wrap:break-word}
.risk-hint{font-size:12.5px;color:var(--muted);margin-top:2px;overflow-wrap:break-word}
.bars{display:flex;gap:7px;align-items:flex-end;height:48px;margin-top:auto;padding-top:4px}
.bars i{
  flex:1;background:var(--bar);border-radius:4px;cursor:pointer;
  transition:opacity .15s,transform .12s;min-height:10px;
}
.bars i:hover{opacity:.82;transform:translateY(-1px)}
.bars i:last-child{background:#ef625c}

/* Sekcja priorytetu #1 i rozkładu kategorii na Pulpicie (bez duplikowania pełnej listy) */
.dash-lower{
  display:grid;
  grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);
  gap:16px;
  margin-top:22px;
}
.panel-box{
  border:1px solid var(--line);
  border-radius:14px;
  padding:20px 22px;
  background:var(--surface);
  min-width:0;
  display:flex;
  flex-direction:column;
}
.panel-box-head{
  display:flex;
  justify-content:space-between;
  align-items:baseline;
  gap:10px;
  margin-bottom:14px;
}
.panel-box-head h3{margin:0;font-size:15.5px;font-weight:700;letter-spacing:-.01em}
.panel-box-head a{font-size:13px;color:var(--blue);cursor:pointer;font-weight:500;text-decoration:none}
.panel-box-head a:hover{text-decoration:underline}

.spotlight{
  display:flex;
  flex-direction:column;
  gap:14px;
  flex:1;
}
.spotlight-top{display:flex;align-items:flex-start;gap:14px}
.spotlight-title{font-size:16px;font-weight:700;line-height:1.35;color:var(--fg);margin:0 0 4px}
.spotlight-desc{margin:0;font-size:13.5px;line-height:1.55;color:var(--muted-strong)}
.spotlight-foot{
  margin-top:auto;
  padding-top:12px;
  border-top:1px solid var(--line);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  flex-wrap:wrap;
}

.cat-list{display:flex;flex-direction:column;gap:10px}
.cat-item{
  display:flex;
  align-items:center;
  gap:12px;
  padding:10px 12px;
  border:1px solid var(--line);
  border-radius:11px;
  background:var(--surface-alt);
  cursor:pointer;
  transition:border-color .13s,background .13s;
}
.cat-item:hover{border-color:var(--blue);background:var(--surface)}
.cat-item-body{flex:1;min-width:0}
.cat-item-row{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:5px}
.cat-item-name{font-size:13.5px;font-weight:600;color:var(--fg);overflow-wrap:break-word}
.cat-item-cnt{font-size:12px;font-weight:650;color:var(--muted-strong);white-space:nowrap}
.cat-track{height:6px;border-radius:999px;background:var(--line-strong);overflow:hidden}
.cat-fill{height:100%;border-radius:999px}
.cat-fill.high{background:var(--red)}
.cat-fill.medium{background:var(--orange)}
.cat-fill.low{background:var(--yellow)}

/* Nagłówki list */
.section-head{
  margin:14px 0 12px;
  display:flex;
  justify-content:space-between;
  align-items:baseline;
  gap:12px;
}
.section-head h2{
  margin:0;font-size:16px;font-weight:700;letter-spacing:-.01em;
  display:flex;align-items:baseline;gap:10px;
}
.section-head small{font-weight:500;color:var(--muted);font-size:13px}

/* Lista zagrożeń / historii */
.list{border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--surface)}
.row{
  display:flex;gap:15px;align-items:center;
  padding:15px 18px;border-bottom:1px solid var(--line);
  cursor:pointer;transition:background .12s;
}
.row:last-child{border-bottom:0}
.row:hover{background:var(--row-hover)}
.row-ico{
  width:42px;height:42px;border-radius:11px;
  display:grid;place-items:center;flex:none;
}
.row-ico svg{width:19px;height:19px}
.row-ico.sm{width:34px;height:34px;border-radius:9px}
.row-ico.sm svg{width:16px;height:16px}
.row-ico.lg{width:48px;height:48px;border-radius:13px}
.row-ico.lg svg{width:22px;height:22px}
.row-ico.high{background:var(--red-bg);color:var(--red-text)}
.row-ico.medium{background:var(--orange-bg);color:var(--orange-text)}
.row-ico.low{background:var(--yellow-bg);color:var(--yellow-text)}
.row-ico.neutral{background:var(--surface-alt);color:var(--muted-strong)}

.row .t{flex:1;min-width:0}
.row .t b{
  display:block;font-size:14.5px;font-weight:650;line-height:1.35;color:var(--fg);
  margin-bottom:3px;overflow-wrap:break-word;
}
.row-sub,code,.mono{
  font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  font-size:12px;color:var(--muted);overflow-wrap:anywhere;
}
.row-sub{
  font-family:inherit;font-size:12.5px;line-height:1.4;display:block;overflow-wrap:break-word;
}
.row-sub code{font-size:12px;color:var(--muted-strong)}
.row-status{font-size:12.5px;color:var(--muted);white-space:nowrap;flex:none}
.row-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap;flex:none}
.badge{padding:5px 12px;border-radius:8px;font-size:12px;font-weight:650;white-space:nowrap;flex:none}
.badge.high{background:var(--red-bg);color:var(--red-text)}
.badge.medium{background:var(--orange-bg);color:var(--orange-text)}
.badge.low{background:var(--yellow-bg);color:var(--yellow-text)}
.badge.ok{background:var(--green-bg);color:var(--green-text)}
.chev{color:#a2a9b6;font-size:18px;line-height:1;transition:transform .12s,color .12s;flex:none}
.row:hover .chev{transform:translateX(2px);color:var(--muted-strong)}

.empty{padding:42px 24px;text-align:center;color:var(--muted);font-size:14px}
.guide-steps{
  display:grid;grid-template-columns:repeat(3,1fr);gap:14px;
  max-width:760px;margin:20px auto 0;text-align:left;
}
.guide-step{
  background:var(--surface-alt);border:1px solid var(--line);border-radius:12px;padding:15px 16px;
}
.guide-step b{display:block;color:var(--fg);font-size:13.5px;margin:6px 0 4px}
.guide-step span{font-size:12.5px;color:var(--muted-strong)}

/* Filtry w zakładce Zagrożenia */
.filters{
  display:flex;align-items:center;justify-content:space-between;
  gap:12px;flex-wrap:wrap;margin-bottom:14px;
}
.filter-pills{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.fpill{
  border:1px solid var(--line-strong);background:var(--surface);color:var(--muted-strong);
  border-radius:999px;padding:6px 13px;font:inherit;font-size:12.5px;font-weight:500;cursor:pointer;
}
.fpill:hover{background:var(--surface-alt);color:var(--fg)}
.fpill.on{background:var(--fg);color:var(--surface);border-color:var(--fg)}
.fpill.cat-active{background:var(--blue-soft);color:var(--blue);border-color:var(--blue);font-weight:600}
.search-box{
  padding:7px 14px;border:1px solid var(--line-strong);border-radius:999px;
  background:var(--surface);color:var(--fg);font:inherit;font-size:13px;outline:none;min-width:220px;
}
.search-box:focus{border-color:var(--blue)}

/* Kreator Nowy skan (dedykowana zakładka) */
.scan-card{
  background:var(--surface-alt);
  border:1px solid var(--line-strong);
  border-radius:16px;
  padding:22px 24px;
  max-width:920px;
}
.step-label{
  display:flex;align-items:center;gap:8px;
  font-size:13px;font-weight:650;color:var(--fg);margin:16px 0 8px;
}
.step-label:first-of-type{margin-top:0}
.step-num{
  width:21px;height:21px;border-radius:50%;
  background:var(--blue-soft);color:var(--blue);
  font-size:11.5px;font-weight:700;display:grid;place-items:center;flex:none;
}
.url-row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.url-row input[type=text]{
  flex:1;min-width:240px;padding:11px 16px;
  border:1px solid var(--line-strong);border-radius:12px;
  background:var(--surface);font:inherit;font-size:14px;outline:none;color:var(--fg);
}
.url-row input[type=text]:focus{border-color:var(--blue);box-shadow:0 0 0 3px rgba(10,108,240,.14)}

.mode-grid{
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;align-items:stretch;
}
.mode-card{
  display:flex;flex-direction:column;align-items:flex-start;justify-content:flex-start;
  width:100%;min-width:0;background:var(--surface);
  border:1.5px solid var(--line-strong);border-radius:12px;padding:14px 15px;
  cursor:pointer;transition:border-color .14s,background .14s,box-shadow .14s;
  text-align:left;overflow:hidden;
}
.mode-card:hover{border-color:#98a8c4}
.mode-card.on{
  border-color:var(--blue);background:var(--blue-soft);
  box-shadow:0 0 0 2px rgba(10,108,240,.12);
}
.mode-card-top{
  display:flex;flex-direction:column;align-items:flex-start;gap:6px;
  width:100%;min-width:0;margin-bottom:8px;
}
.mode-card b{font-size:14px;font-weight:700;line-height:1.25;color:var(--fg);overflow-wrap:break-word}
.mode-tag{
  display:inline-block;font-size:11px;font-weight:650;line-height:1.3;
  padding:3px 9px;border-radius:999px;max-width:100%;white-space:normal;overflow-wrap:break-word;
}
.mode-tag.safe{background:var(--green-bg);color:var(--green-text)}
.mode-tag.med{background:var(--orange-bg);color:var(--orange-text)}
.mode-tag.hard{background:var(--red-bg);color:var(--red-text)}
.mode-card p{margin:0;font-size:12.5px;line-height:1.45;color:var(--muted-strong);overflow-wrap:break-word}

.attack-preview{
  margin-top:12px;padding:12px 15px;border-radius:12px;
  font-size:12.5px;line-height:1.5;display:flex;gap:11px;align-items:flex-start;
}
.attack-preview.safe{background:var(--green-bg);border:1px solid var(--green-line);color:var(--green-text)}
.attack-preview.med{background:var(--orange-bg);border:1px solid #f7d5b2;color:var(--orange-text)}
.attack-preview.hard{background:var(--red-bg);border:1px solid #f5c6c6;color:var(--red-text)}
.attack-preview svg{width:18px;height:18px;flex:none;margin-top:1px}
.attack-preview b{display:block;font-size:13px;margin-bottom:2px}

.opts{display:none;width:100%;font-size:12.5px;color:var(--muted-strong);margin-top:10px}
.opts.show{display:block}
.consent-box{
  margin-top:8px;padding:12px 14px;background:var(--surface);
  border:1px solid var(--line-strong);border-radius:12px;
}
.check-line{
  display:flex;gap:10px;align-items:flex-start;cursor:pointer;
  font-size:13px;line-height:1.45;color:var(--fg);
}
.check-line input[type=checkbox]{accent-color:var(--blue);width:16px;height:16px;margin-top:2px;flex:none}
.check-detail{color:var(--muted-strong);font-size:12.5px}
.submit-bar{margin-top:14px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}

/* ======================================================
   WIDOK SZCZEGÓŁÓW ZAGROŻENIA (ZRZUT EKRANU 2)
   ====================================================== */
.crumb{
  color:var(--muted);font-size:13px;margin:2px 0 18px;
  display:flex;align-items:center;gap:7px;flex-wrap:wrap;
}
.crumb button{background:none;border:0;color:var(--muted);cursor:pointer;font:inherit;padding:0}
.crumb button:hover{color:var(--blue);text-decoration:underline}
.crumb b{color:var(--fg);font-weight:600}

.detail-head{display:flex;align-items:center;gap:16px;margin-bottom:22px;flex-wrap:wrap}
.detail-head-text{flex:1;min-width:200px}
.detail-head-text h2{
  margin:0;font-size:21px;font-weight:700;letter-spacing:-.02em;color:var(--fg);
  line-height:1.28;overflow-wrap:break-word;
}
.detail-head-text .detail-sub{display:block;margin-top:4px;font-size:13px;color:var(--muted);overflow-wrap:break-word}

.detail-grid{
  display:grid;
  grid-template-columns:minmax(0,1.52fr) minmax(290px,1fr);
  gap:20px;
  align-items:stretch;
}

/* Czarny ekran — miejsce zarezerwowane na przyszłą animację */
.anim-placeholder{
  position:relative;border-radius:16px;min-height:286px;
  background:radial-gradient(ellipse at 50% 42%,#17243b 0%,#0b101b 65%,#070a11 100%);
  border:1px solid #162033;overflow:hidden;
  display:flex;flex-direction:column;justify-content:space-between;padding:18px 20px;user-select:none;
}
.anim-caption-top{
  font-size:11px;font-weight:600;letter-spacing:.09em;text-transform:uppercase;color:rgba(255,255,255,.74);
}
.anim-center{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;flex:1}
.anim-play{
  width:60px;height:60px;border-radius:50%;
  background:rgba(255,255,255,.14);border:1.5px solid rgba(255,255,255,.28);
  color:#fff;display:grid;place-items:center;cursor:pointer;
  transition:transform .16s,background .16s;backdrop-filter:blur(6px);
}
.anim-play:hover{transform:scale(1.06);background:rgba(255,255,255,.22)}
.anim-play svg{width:22px;height:22px;margin-left:3px}
.anim-note{
  font-size:12.5px;color:rgba(255,255,255,.68);text-align:center;
  max-width:340px;opacity:0;transition:opacity .2s;line-height:1.45;
}
.anim-note.show{opacity:1}
.anim-time{
  align-self:flex-start;background:rgba(0,0,0,.52);border:1px solid rgba(255,255,255,.1);
  color:rgba(255,255,255,.86);font:500 11.5px ui-monospace,SFMono-Regular,Menlo,monospace;
  padding:3px 9px;border-radius:6px;
}

/* Karta SZCZEGÓŁY WYKRYCIA */
.det-card{
  background:var(--surface);border:1px solid var(--line);border-radius:14px;
  padding:18px 20px;display:flex;flex-direction:column;min-width:0;overflow:hidden;
}
.det-card h4{
  margin:0 0 10px;font-size:11px;letter-spacing:.07em;text-transform:uppercase;
  color:var(--muted);font-weight:600;
}
.kv{
  display:flex;justify-content:space-between;align-items:baseline;
  gap:12px;padding:10px 0;border-bottom:1px solid var(--line);font-size:13px;min-width:0;
}
.kv:last-of-type{border-bottom:0}
.kv-k{color:var(--muted);flex:none;white-space:nowrap}
.kv-v{color:var(--fg);text-align:right;min-width:0;overflow-wrap:anywhere;word-break:break-word;font-weight:500}
.kv-v.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px}
.kv-v.red{color:var(--red-text);font-weight:600}
.conf-block{margin-top:auto;padding-top:10px;border-top:1px solid var(--line)}
.conf-head{display:flex;justify-content:space-between;align-items:baseline;gap:8px;flex-wrap:wrap;font-size:13px;margin-bottom:8px}
.conf-head .kv-k{white-space:normal}
.conf-pct{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-weight:700;color:var(--red-text);font-size:13px;flex:none}
.conf-track{height:7px;border-radius:999px;background:var(--line);overflow:hidden}
.conf-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#f59e0b 0%,#e53935 100%)}

/* Różowe pigułki skutków */
.impacts{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.impact-pill{
  display:inline-flex;align-items:center;gap:8px;
  background:var(--red-bg);color:var(--red-text);border-radius:10px;
  padding:9px 14px;font-size:13px;font-weight:550;
}
.impact-pill svg{width:15px;height:15px;flex:none;opacity:.9}

/* Zielony baner ZALECANE DZIAŁANIE */
.fix-banner{
  margin-top:20px;background:var(--green-bg);border:1px solid var(--green-line);
  border-radius:14px;padding:18px 22px;
}
.fix-top{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
.fix-left{display:flex;align-items:center;gap:14px}
.fix-ico{
  width:42px;height:42px;border-radius:11px;background:var(--surface);color:var(--green);
  display:grid;place-items:center;box-shadow:0 1px 3px rgba(15,23,42,.06);flex:none;
}
.fix-ico svg{width:20px;height:20px}
.fix-kicker{font-size:11px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--green-text)}
.fix-title{font-size:16px;font-weight:700;color:var(--fg);margin-top:1px}
.fix-body{display:none;margin-top:16px;padding-top:16px;border-top:1px solid rgba(27,126,60,.18)}
.fix-body.open{display:block}
.fix-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.fix-box{
  background:rgba(255,255,255,.84);border:1px solid rgba(27,126,60,.15);
  border-radius:12px;padding:15px 17px;min-width:0;overflow-wrap:break-word;
}
.fix-box h5{margin:0 0 7px;font-size:11.5px;letter-spacing:.05em;text-transform:uppercase;color:var(--green-text)}
.fix-box p{margin:0;font-size:13.5px;line-height:1.58;color:var(--fg);white-space:pre-wrap;overflow-wrap:break-word}
.fix-steps{margin:0;padding-left:18px;font-size:13.5px;line-height:1.6;color:var(--fg)}
.fix-steps li{margin-bottom:5px;overflow-wrap:break-word}
.fix-actions-row{
  margin-top:14px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
}
.tech-details{
  margin-top:14px;background:rgba(255,255,255,.65);border:1px solid rgba(27,126,60,.16);
  border-radius:11px;padding:10px 14px;
}
.tech-details summary{cursor:pointer;font-size:12.5px;font-weight:600;color:var(--muted-strong);user-select:none}
.tech-meta{margin-top:10px;display:flex;gap:8px;flex-wrap:wrap}
.tech-chip{
  background:var(--surface);border:1px solid var(--line-strong);border-radius:8px;
  padding:4px 10px;font:500 12px ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted-strong);
  max-width:100%;overflow-wrap:anywhere;
}
.evidence-pre{
  margin:10px 0 0;padding:12px 14px;background:#111622;color:#e2e8f0;
  border-radius:10px;font:12px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;
  overflow-x:auto;white-space:pre-wrap;word-break:break-all;
}

/* Ustawienia */
.settings-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.set-card{
  border:1px solid var(--line);border-radius:14px;padding:20px;background:var(--surface);
  min-width:0;overflow:hidden;display:flex;flex-direction:column;
}
.set-card h3{margin:0 0 4px;font-size:15.5px;font-weight:700}
.set-card .sub{margin-bottom:14px}
.set-row{
  display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;
  gap:10px 14px;padding:11px 0;border-bottom:1px solid var(--line);font-size:13.5px;
}
.set-row > div{min-width:0;flex:1 1 180px}
.set-row:last-of-type{border-bottom:0}
.set-row-sub{display:block;font-size:12px;color:var(--muted);margin-top:2px;line-height:1.4}
.set-select{
  padding:7px 12px;border:1px solid var(--line-strong);border-radius:9px;
  background:var(--surface);font:inherit;font-size:13px;color:var(--fg);max-width:100%;
}
.set-actions{margin-top:auto;padding-top:14px;display:flex;gap:10px;flex-wrap:wrap}

.seg{
  display:inline-flex;background:var(--surface-alt);border:1px solid var(--line-strong);
  border-radius:10px;padding:3px;gap:2px;max-width:100%;
}
.seg button{
  border:0;background:transparent;color:var(--muted-strong);
  padding:5px 11px;border-radius:7px;font-size:12.5px;font-weight:550;cursor:pointer;
  transition:background .14s,color .14s,box-shadow .14s;white-space:nowrap;
}
.seg button:hover{color:var(--fg)}
.seg button.on{
  background:var(--surface);color:var(--fg);font-weight:650;
  box-shadow:0 1px 3px rgba(15,23,42,.1);
}
.switch{position:relative;display:inline-block;width:42px;height:24px;flex:none;cursor:pointer}
.switch input{opacity:0;width:0;height:0;position:absolute}
.switch span{
  position:absolute;inset:0;border-radius:999px;background:var(--line-strong);transition:background .16s;
}
.switch span::after{
  content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;
  border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.22);transition:transform .16s;
}
.switch input:checked + span{background:var(--blue)}
.switch input:checked + span::after{transform:translateX(18px)}

/* Tryb ciemny — dopracowane kontrasty */
html[data-theme="dark"] nav a{color:var(--muted-strong)}
html[data-theme="dark"] nav a:hover{background:rgba(255,255,255,.06);color:var(--fg)}
html[data-theme="dark"] nav a.on{background:var(--surface-alt);color:var(--fg);box-shadow:0 1px 4px rgba(0,0,0,.35),0 0 0 1px var(--line-strong)}
html[data-theme="dark"] .nav-count.zero{background:var(--surface-alt);color:var(--muted)}
html[data-theme="dark"] .btn.ghost:hover{background:#232b3b;border-color:#424e66}
html[data-theme="dark"] .btn.del{background:transparent;border-color:rgba(255,122,125,.35);color:var(--red-text)}
html[data-theme="dark"] .btn.del:hover{background:var(--red-bg)}
html[data-theme="dark"] .mode-card:hover{border-color:#4d5c7a}
html[data-theme="dark"] .mode-card.on{background:rgba(59,139,255,.13);border-color:var(--blue)}
html[data-theme="dark"] .bars i:last-child{background:#f06560}
html[data-theme="dark"] .row-sub code{color:#a8b3c9}
html[data-theme="dark"] .conf-track{background:#242c3d}
html[data-theme="dark"] .fix-box,
html[data-theme="dark"] .tech-details{background:rgba(20,24,34,.78);border-color:rgba(57,199,101,.24)}
html[data-theme="dark"] .fpill.on{background:var(--blue);border-color:var(--blue);color:#fff}
html[data-theme="dark"] .msg.info{background:rgba(59,139,255,.16);color:#8ec0ff;border-color:rgba(59,139,255,.35)}
html[data-theme="dark"] .msg.err{background:var(--red-bg);color:#ff8f91;border-color:rgba(255,122,125,.35)}
html[data-theme="dark"] .attack-preview.med{border-color:rgba(238,131,34,.35)}
html[data-theme="dark"] .attack-preview.hard{border-color:rgba(224,45,48,.35)}
html[data-theme="dark"] .seg button.on{background:#263044;box-shadow:0 1px 4px rgba(0,0,0,.4)}
html[data-theme="dark"] .set-select{background:var(--surface-alt)}

/* Responsywność */
@media(max-width:1120px){
  .cards{grid-template-columns:1fr 1fr}
  .dash-lower,.mode-grid{grid-template-columns:1fr}
}
@media(max-width:980px){
  .detail-grid,.fix-grid,.settings-grid,.guide-steps{grid-template-columns:1fr}
}
@media(max-width:820px){
  body{padding:0}
  .shell{border-radius:0;border:0;min-height:100vh}
  .workspace{flex-direction:column}
  aside{width:100%;border-right:0;border-bottom:1px solid var(--line);padding:12px 16px}
  .brand{padding:0 0 10px;margin-bottom:8px}
  .brand-full,.nav-spacer,.nav-hint{display:none}
  nav{flex-direction:row;overflow-x:auto}
  header,section#view{padding-left:18px;padding-right:18px}
  .msg{margin-left:18px;margin-right:18px}
  .row{flex-wrap:wrap}
  .row-status{display:none}
}

/* Druk / Eksport PDF */
@media print{
  body{padding:0;background:#fff;color:#14171f}
  .shell{box-shadow:none;border:0;border-radius:0;max-width:none}
  .titlebar,aside,.head-actions,.msg,.crumb,.anim-play,.fix-actions-row{display:none!important}
  .fix-body{display:block!important}
  header{padding:0 0 12px;border-bottom:1px solid var(--line)}
  section#view{padding:16px 0 0}
}
</style>
</head>
<body>
<div class="shell">
  <div class="titlebar">
    <span class="dots"><i></i><i></i><i></i></span>
    <span class="titlebar-url" id="tb-url">agentguard.local/pulpit</span>
  </div>

  <div class="workspace">
    <aside>
      <div class="brand" onclick="go('dash')" title="Projekt i implementacja systemu analizy bezpieczeństwa aplikacji internetowych z wykorzystaniem architektury wieloagentowej.">
        <div class="brand-row">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3l7 3v5c0 4.8-3.1 8.5-7 10-3.9-1.5-7-5.2-7-10V6l7-3z"/>
            <path d="M9.2 12.2l1.9 1.9 3.9-4"/>
          </svg>
          <span>AgentGuard</span>
        </div>
        <div class="brand-full">Projekt i implementacja systemu analizy bezpieczeństwa aplikacji internetowych z wykorzystaniem architektury wieloagentowej.</div>
      </div>

      <nav>
        <a data-view="dash" class="on">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/></svg>
          Pulpit
        </a>
        <a data-view="threats">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5c0 4.8-3.1 8.5-7 10-3.9-1.5-7-5.2-7-10V6l7-3z"/></svg>
          Zagrożenia
          <span class="nav-count zero" id="nav-threat-badge" style="display:none">0</span>
        </a>
        <a data-view="scan">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/></svg>
          Nowy skan
        </a>
        <a data-view="history">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><polyline points="14 3 14 8 19 8"/><line x1="9" y1="13" x2="15" y2="13"/><line x1="9" y1="17" x2="13" y2="17"/></svg>
          Historia i raporty
        </a>
        <a data-view="settings">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.08a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.08a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
          Ustawienia
        </a>
      </nav>

      <div class="nav-spacer"></div>
      <div class="nav-hint" id="active-site-box" style="display:none">
        <b>Aktywna strona</b>
        <span id="active-site-name">—</span>
      </div>
    </aside>

    <main>
      <header id="page-header">
        <div class="head-left">
          <h1 id="title">Pulpit bezpieczeństwa</h1>
          <div class="sub" id="subtitle">Przegląd stanu bezpieczeństwa Twojej strony</div>
        </div>
        <div class="head-actions" id="head-actions"></div>
      </header>

      <div class="msg" id="msg"></div>
      <section id="view"></section>
    </main>
  </div>
</div>

<script>
const APP_SHORT="AgentGuard";
const APP_FULL="Projekt i implementacja systemu analizy bezpieczeństwa aplikacji internetowych z wykorzystaniem architektury wieloagentowej.";
const $=s=>document.querySelector(s);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

let current=null, view="dash", detailIdx=0, threatFilter="all", threatCategory="", threatQuery="", polling=null;
let cachedStatus=null, statusLoading=false;
let scanDraft={url:"",mode:"baseline",ajax:false,consent:false};

/* Ustawienia użytkownika zapisywane lokalnie w przeglądarce */
const DEFAULT_PREFS={
  theme:"light",       // "light" | "dark" | "system"
  autoFix:false,       // automatyczne rozwijanie instrukcji naprawy
  showTech:false,      // domyślne rozwijanie szczegółów technicznych
  mode:"baseline",     // "baseline" | "focused" | "full"
  ajax:false,
  spiderMin:0,         // 0 = domyślny (2 min)
  scanMin:0,           // 0 = domyślny (15 min)
  sound:true,
  notify:false,
};

function loadPrefs(){
  const p={...DEFAULT_PREFS};
  try{
    const raw=localStorage.getItem("agentguard_prefs")||localStorage.getItem("sabai_prefs")||localStorage.getItem("sygnal_prefs");
    if(raw){
      const parsed=JSON.parse(raw);
      Object.keys(DEFAULT_PREFS).forEach(k=>{if(k in parsed)p[k]=parsed[k]});
    }
  }catch(_){}
  return p;
}
let prefs=loadPrefs();
scanDraft.mode=prefs.mode;
scanDraft.ajax=!!prefs.ajax;

function persistPrefs(){
  try{localStorage.setItem("agentguard_prefs",JSON.stringify(prefs))}catch(_){}
}

const sysDarkQuery=window.matchMedia?window.matchMedia("(prefers-color-scheme: dark)"):null;
function applyAppearance(){
  const effectiveTheme=prefs.theme==="system"?(sysDarkQuery&&sysDarkQuery.matches?"dark":"light"):prefs.theme;
  document.documentElement.setAttribute("data-theme",effectiveTheme);
}
if(sysDarkQuery){
  const onSysChange=()=>{if(prefs.theme==="system")applyAppearance()};
  if(sysDarkQuery.addEventListener)sysDarkQuery.addEventListener("change",onSysChange);
  else if(sysDarkQuery.addListener)sysDarkQuery.addListener(onSysChange);
}
applyAppearance();

function playDoneSound(){
  try{
    const Ctx=window.AudioContext||window.webkitAudioContext;
    if(!Ctx)return;
    const ctx=new Ctx();
    const tone=(freq,start,dur)=>{
      const osc=ctx.createOscillator(), gain=ctx.createGain();
      osc.type="sine";osc.frequency.value=freq;
      gain.gain.setValueAtTime(0.001,start);
      gain.gain.exponentialRampToValueAtTime(0.11,start+0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001,start+dur);
      osc.connect(gain);gain.connect(ctx.destination);
      osc.start(start);osc.stop(start+dur);
    };
    const t=ctx.currentTime;
    tone(587.33,t,0.18);
    tone(880.0,t+0.13,0.28);
  }catch(_){}
}

function sendDoneNotification(target){
  try{
    if(prefs.notify&&"Notification" in window&&Notification.permission==="granted"){
      new Notification(`${APP_SHORT} — skan zakończony`,{
        body:`Sprawdzanie strony ${cleanHost(target)} zostało ukończone. Kliknij, aby zobaczyć wyniki.`
      });
    }
  }catch(_){}
}

/* Opisy trybów skanowania / ataku */
const MODE_META={
  baseline:{
    short:"szybki przegląd (bez ataków)",
    level:"safe",
    btnClass:"btn btn-wrap",
    btnText:"Rozpocznij bezpieczny skan",
    consentDetail:"(skan wykona wyłącznie bezpieczny przegląd strony jak zwykły odwiedzający — nic nie zmieni ani nie obciąży serwera)",
    previewTitle:"Co dokładnie zrobi ten test?",
    previewBody:"Skaner otworzy publiczne podstrony i sprawdzi konfigurację zabezpieczeń (szyfrowanie HTTPS, ochronę ciasteczek, nagłówki przeglądarki i ujawnione dane). Nie wysyła żadnych prób włamania, więc jest całkowicie bezpieczny dla działającej strony.",
  },
  focused:{
    short:"test głównych luk (kontrolowany atak)",
    level:"med",
    btnClass:"btn warn btn-wrap",
    btnText:"Potwierdź atak",
    consentDetail:"(skan wyśle kontrolowane próby ataku na najważniejsze luki: wstrzykiwanie do bazy SQL, złośliwe skrypty XSS, dostęp do prywatnych plików oraz fałszywe przekierowania)",
    previewTitle:"Uwaga — co dokładnie zrobi ten atak testowy?",
    previewBody:"Program przeprowadzi symulację najczęstszych ataków hakerskich: wpisze testowe komendy w formularze i pola wyszukiwania, sprawdzi czy da się odczytać prywatne pliki serwera oraz czy linki nie pozwalają na podmianę adresu. Może chwilowo obciążyć stronę.",
  },
  full:{
    short:"pełny test ataku",
    level:"hard",
    btnClass:"btn danger btn-wrap",
    btnText:"Potwierdź atak",
    consentDetail:"(skan przeprowadzi pełną symulację ataków na wszystkie wykryte podstrony i formularze — mocno obciąży serwer i może zostawić wpisy testowe w logach lub formularzach)",
    previewTitle:"Uwaga — co dokładnie zrobi pełny atak testowy?",
    previewBody:"Program przetestuje stronę wszystkimi dostępnymi metodami ataku (włamania do bazy, wstrzykiwanie skryptów, próby odczytu plików systemowych, obchodzenie zabezpieczeń). Uruchamiaj najlepiej na kopii testowej lub poza godzinami szczytu.",
  },
};

function cleanHost(u){
  return String(u||"").replace(/^https?:\/\//i,"").replace(/\/+$/,"").replace(/^host\.docker\.internal/i,"localhost");
}
function fmtRelative(t){
  const d=new Date(t);
  if(isNaN(d))return t||"";
  const now=new Date();
  const sameDay=d.getFullYear()===now.getFullYear()&&d.getMonth()===now.getMonth()&&d.getDate()===now.getDate();
  const hm=d.toLocaleTimeString("pl-PL",{hour:"2-digit",minute:"2-digit"});
  if(sameDay)return `dziś ${hm}`;
  return d.toLocaleString("pl-PL",{day:"2-digit",month:"short",hour:"2-digit",minute:"2-digit"});
}
function pluralPozycje(n){
  if(n===1)return "1 pozycja";
  const m10=n%10,m100=n%100;
  if(m10>=2&&m10<=4&&(m100<12||m100>14))return `${n} pozycje`;
  return `${n} pozycji`;
}

const ICONS={
  mail:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><polyline points="3 7 12 13 21 7"/></svg>',
  code:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/><line x1="14" y1="4" x2="10" y2="20"/></svg>',
  eye:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>',
  db:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12c0 1.66 3.58 3 8 3s8-1.34 8-3"/></svg>',
  lock:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
  shield:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5c0 4.8-3.1 8.5-7 10-3.9-1.5-7-5.2-7-10V6l7-3z"/><line x1="12" y1="9" x2="12" y2="13"/><circle cx="12" cy="16" r=".6" fill="currentColor"/></svg>',
  file:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><polyline points="14 3 14 8 19 8"/></svg>',
  clock:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>',
  user:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><line x1="19" y1="8" x2="19" y2="14"/><line x1="22" y1="11" x2="16" y2="11"/></svg>',
  link:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>',
  globe:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><line x1="3" y1="12" x2="21" y2="12"/><path d="M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18z"/></svg>',
  check:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="4"/><polyline points="8.5 12.5 11 15 15.5 9.5"/></svg>',
  plus:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
  refresh:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><polyline points="21 3 21 9 15 9"/></svg>',
  play:'<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="6 4 20 12 6 20 6 4"/></svg>',
  copy:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
  info:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><line x1="12" y1="16" x2="12" y2="12"/><circle cx="12" cy="8.5" r=".6" fill="currentColor"/></svg>',
};

function categoryIcon(cat){
  const map={
    injection:"db",xss:"code",files:"file",redirect:"link",clickjacking:"shield",
    cookies:"lock",cross_site:"mail",outdated:"clock",headers:"shield",
    info_leak:"eye",third_party:"code",transport:"globe",other:"shield"
  };
  return ICONS[map[cat]||"shield"];
}

function categoryPlainType(cat){
  const map={
    injection:"Włamanie do bazy danych",
    xss:"Złośliwy kod na stronie",
    files:"Dostęp do prywatnych plików",
    redirect:"Fałszywe przekierowanie",
    clickjacking:"Ukryte przyciski na stronie",
    cookies:"Słaba ochrona logowania",
    cross_site:"Podszycie pod użytkownika",
    outdated:"Przestarzałe oprogramowanie",
    headers:"Brak ochrony przeglądarki",
    info_leak:"Zbyt wiele danych o serwerze",
    third_party:"Skrypty z obcych stron",
    transport:"Brak pełnego szyfrowania",
    other:"Błąd w ustawieniach strony"
  };
  return map[cat]||"Problem z konfiguracją";
}

function categoryImpacts(cat){
  const map={
    injection:[["db","Wyciek bazy klientów"],["user","Przejęcie kont"],["lock","Usunięcie lub zmiana danych"]],
    xss:[["lock","Kradzież logowania"],["user","Przejęcie konta odwiedzającego"],["code","Podmiana treści na stronie"]],
    files:[["file","Odczyt prywatnych plików"],["lock","Wyciek haseł i kluczy"],["eye","Podgląd kodu strony"]],
    redirect:[["link","Przekierowanie na fałszywą stronę"],["lock","Wyłudzenie haseł"],["user","Utrata zaufania klientów"]],
    clickjacking:[["shield","Nieświadome kliknięcia"],["user","Niechciane akcje na koncie"],["lock","Wyłudzenie zgód"]],
    cookies:[["lock","Kradzież hasła / sesji"],["user","Przejęcie konta"],["clock","Dostęp bez logowania"]],
    cross_site:[["user","Działania w imieniu klienta"],["lock","Zmiana danych na koncie"],["mail","Wyciek prywatnych danych"]],
    outdated:[["shield","Wykorzystanie znanej dziury"],["user","Przejęcie kontroli nad stroną"],["clock","Ryzyko włamania"]],
    headers:[["code","Łatwiejsze wstrzyknięcie kodu"],["shield","Przejęcie kliknięć"],["lock","Słabsza ochrona odwiedzających"]],
    info_leak:[["eye","Podpowiedź dla hakera"],["shield","Ułatwienie dalszych ataków"],["file","Ujawnienie ustawień"]],
    third_party:[["code","Podmiana skryptu przez obcą stronę"],["lock","Kradzież danych z formularzy"],["user","Utrata kontroli nad treścią"]],
    transport:[["globe","Podsłuch danych w Wi‑Fi"],["lock","Kradzież haseł w sieci"],["shield","Podmiana zawartości strony"]],
    other:[["shield","Osłabienie ochrony strony"],["eye","Warto sprawdzić ustawienia"],["clock","Ryzyko drobnych błędów"]],
  };
  return map[cat]||map.other;
}

function categoryPlainSteps(cat,fallback){
  const map={
    injection:[
      "Poproś programistę o przejście na bezpieczne zapytania parametryzowane (prepared statements), żeby wpisy z formularzy nigdy nie były traktowane jak polecenia dla bazy.",
      "Dodaj sprawdzanie poprawności danych wpisywanych przez użytkowników w formularzach.",
      "Ogranicz uprawnienia konta bazy danych tylko do tych tabel, których strona naprawdę potrzebuje."
    ],
    xss:[
      "Zabezpiecz wyświetlanie wszystkich treści wpisywanych przez użytkowników, aby przeglądarka traktowała je jako zwykły tekst, a nie kod.",
      "Włącz nagłówek Content-Security-Policy (CSP), który blokuje uruchamianie nieznanych skryptów.",
      "Po poprawce wykonaj ponowny skan, aby upewnić się, że problem zniknął."
    ],
    files:[
      "Usuń z katalogu publicznego strony wszystkie kopie zapasowe, stare pliki i pliki konfiguracyjne.",
      "Wyłącz w ustawieniach serwera podgląd listy plików w folderach (tzw. listowanie katalogów).",
      "Zablokuj dostęp z internetu do plików, które mają być widoczne tylko dla administratora."
    ],
    redirect:[
      "Nie pozwalaj, aby adres docelowy przekierowania pochodził bezpośrednio z linku klikniętego przez użytkownika.",
      "Ogranicz przekierowania wyłącznie do podstron wewnątrz Twojej własnej domeny."
    ],
    clickjacking:[
      "Włącz w ustawieniach serwera ochronę przed osadzaniem strony w obcych ramkach (nagłówki X-Frame-Options lub CSP frame-ancestors)."
    ],
    cookies:[
      "Włącz w plikach cookie flagi HttpOnly, Secure oraz SameSite — przeglądarka automatycznie ochroni sesję przed kradzieżą.",
      "Upewnij się, że numer sesji użytkownika nigdy nie pojawia się w adresie URL."
    ],
    cross_site:[
      "Dodaj jednorazowe kody ochronne (tokeny CSRF) do wszystkich formularzy, które zmieniają dane lub wysyłają zamówienia.",
      "Ustaw ograniczenie CORS wyłącznie do własnych, zaufanych adresów stron."
    ],
    outdated:[
      "Zaktualizuj oprogramowanie serwera, CMS lub używane wtyczki do najnowszej, wspieranej wersji.",
      "Usuń nieużywane wtyczki i motywy, które nie dostają już poprawek bezpieczeństwa.",
      "Włącz regularne przypomnienia o aktualizacjach raz w miesiącu."
    ],
    headers:[
      "Poproś administratora hostingu lub programistę o dodanie brakujących nagłówków bezpieczeństwa (CSP, X-Content-Type-Options, Permissions-Policy).",
      "To zazwyczaj kilka linijek w ustawieniach serwera WWW — nie wymaga przebudowy strony."
    ],
    info_leak:[
      "Ukryj w ustawieniach serwera dokładne numery wersji używanego oprogramowania (np. PHP, Apache, Nginx).",
      "Wyłącz pokazywanie szczegółowych komunikatów błędów dla zwykłych odwiedzających stronę."
    ],
    third_party:[
      "Sprawdź, czy wszystkie zewnętrzne skrypty (np. czcionki, widżety, biblioteki) są rzeczywiście potrzebne.",
      "Dodaj do nich sumy kontrolne (atrybut integrity) lub wgraj je na własny serwer, aby nikt z zewnątrz nie mógł ich podmienić."
    ],
    transport:[
      "Włącz certyfikat SSL (zielona kłódka / HTTPS) na całej stronie i ustaw automatyczne przekierowanie ze starego adresu http:// na https://.",
      "Dodaj nagłówek HSTS, który mówi przeglądarce, aby zawsze łączyła się z Twoją stroną wyłącznie szyfrowanym połączeniem."
    ],
  };
  if(map[cat])return map[cat];
  return fallback?[fallback]:["Przekaż szczegóły techniczne osobie opiekującej się stroną lub firmie hostingowej."];
}

function formatPlace(path){
  if(!path||path==="/")return "Strona główna (/)";
  return path;
}
function formatChannelHuman(f){
  const isHttps=(f.uri||"").toLowerCase().startsWith("https://");
  const isPost=(f.method||"").toUpperCase()==="POST";
  if(isPost)return isHttps?"Formularz (HTTPS)":"Formularz (HTTP)";
  return isHttps?"Szyfrowana strona (HTTPS)":"Zwykłe połączenie (HTTP)";
}
function confidenceLabelHuman(pct){
  if(pct>=90)return "bardzo wysoka";
  if(pct>=70)return "wysoka";
  if(pct>=50)return "średnia — warto sprawdzić";
  return "wstępna — warto potwierdzić";
}

function setMsg(kind,html){const m=$("#msg");m.className="msg show "+kind;m.innerHTML=html}
function clearMsg(){$("#msg").className="msg"}
async function api(path,opt){const r=await fetch(path,opt);const d=await r.json();if(!r.ok)throw new Error(d.error||"Wystąpił nieoczekiwany błąd.");return d}

document.querySelectorAll("nav a").forEach(a=>a.onclick=()=>go(a.dataset.view));

function go(v,extra){
  view=v;
  if(v==="detail"&&typeof extra==="number")detailIdx=extra;
  if(v==="scan"&&typeof extra==="string"){scanDraft.url=cleanHost(extra)}
  if(v==="threats"&&typeof extra==="string"){threatCategory=extra;threatFilter="all"}
  else if(v!=="threats"&&v!=="detail"){threatCategory=""}
  document.querySelectorAll("nav a").forEach(a=>a.classList.toggle("on",a.dataset.view===(v==="detail"?"threats":v)));
  render();
}

function openNewScan(prefillUrl=""){
  scanDraft.url=prefillUrl?cleanHost(prefillUrl):"";
  scanDraft.mode=MODE_META[prefs.mode]?prefs.mode:"baseline";
  scanDraft.ajax=!!prefs.ajax;
  go("scan");
  setTimeout(()=>{const inp=$("#url");if(inp){inp.focus();if(prefillUrl)inp.select()}},30);
}

function poll(){
  clearInterval(polling);
  const tick=async()=>{
    const j=await api("/api/job");
    const goBtn=$("#go");
    if(goBtn)goBtn.disabled=j.state==="running";
    const rescanBtn=$("#btn-rescan");
    if(rescanBtn)rescanBtn.disabled=j.state==="running";
    if(j.state==="running"){
      const modeName=(MODE_META[j.mode]||MODE_META.baseline).short;
      const st=j.status?` — ${esc(j.status)}`:"";
      setMsg("info",`<span class="spin"></span><span>Sprawdzam stronę <b>${esc(cleanHost(j.target))}</b> (${modeName})${st} Możesz spokojnie przeglądać inne zakładki — wyniki pojawią się automatycznie.</span>`);
    }else{
      clearInterval(polling);polling=null;
      if(j.state==="done"){
        if(prefs.sound)playDoneSound();
        sendDoneNotification(j.target);
        setMsg("ok","Gotowe! Skan zakończył się pomyślnie — otwarto podsumowanie wyników.");
        await load(j.scan_id);
        go("dash");
      }else if(j.state==="error"){
        setMsg("err",esc(j.error));
      }else{
        clearMsg();
      }
    }
  };
  tick();polling=setInterval(tick,1500);
}

async function load(id){current=await api("/api/scans/"+id)}

async function init(){
  applyAppearance();
  const scans=await api("/api/scans");
  if(scans.length)await load(scans[0].id);
  render();
  fetchStatusAsync(false);
  const j=await api("/api/job");
  if(j.state==="running")poll();
}

function formatRowSub(f){
  const place=formatPlace(f.path?f.path.replace(/\s*\[.*\]$/,""):"/");
  if(f.param)return `<code>${esc(place)}</code> · pole formularza „${esc(f.param)}”`;
  return `<code>${esc(place)}</code> · ${esc(categoryPlainType(f.category))}`;
}

function threatRow(f,i){
  const status=f.tier==="low"?"obserwowane":"nowe";
  return `<div class="row" onclick="go('detail',${i})" title="Kliknij, aby zobaczyć prosty opis i instrukcję naprawy">
    <div class="row-ico ${f.tier}">${categoryIcon(f.category)}</div>
    <div class="t">
      <b>${esc(f.title)}</b>
      <span class="row-sub">${formatRowSub(f)}</span>
    </div>
    <span class="row-status">${status}</span>
    <span class="badge ${f.tier}">${esc(f.tier_label)}</span>
    <span class="chev">›</span>
  </div>`;
}

function updateChrome(){
  const header=$("#page-header"), sub=$("#subtitle"), actions=$("#head-actions"), tb=$("#tb-url");
  const titles={
    dash:"Pulpit bezpieczeństwa",
    threats:"Zagrożenia do naprawienia",
    scan:"Nowy skan strony",
    history:"Historia i raporty",
    settings:"Ustawienia",
    detail:"Szczegóły zagrożenia",
  };
  $("#title").textContent=titles[view]||"Pulpit bezpieczeństwa";

  const badge=$("#nav-threat-badge");
  const siteBox=$("#active-site-box");
  if(current){
    const n=current.real.length;
    badge.style.display="inline-block";
    badge.textContent=n;
    badge.classList.toggle("zero",n===0);
    siteBox.style.display="block";
    $("#active-site-name").textContent=cleanHost(current.target);
  }else{
    badge.style.display="none";
    siteBox.style.display="none";
  }

  const urls={
    dash:"agentguard.local/pulpit",
    threats:"agentguard.local/zagrozenia",
    scan:"agentguard.local/nowy-skan",
    history:"agentguard.local/historia",
    settings:"agentguard.local/ustawienia",
  };
  if(view==="detail"&&current&&current.real[detailIdx]){
    tb.textContent=`agentguard.local/zagrozenia/${current.real[detailIdx].id||("A-"+(detailIdx+1))}`;
  }else{
    tb.textContent=urls[view]||"agentguard.local/pulpit";
  }

  header.classList.toggle("bordered",view==="detail"||view==="settings"||view==="history"||view==="scan");

  if(view==="detail"){
    sub.style.display="none";
    actions.innerHTML=`<button type="button" class="btn ghost" onclick="window.print()">Eksport PDF</button>`;
  }else if(view==="scan"){
    sub.style.display="block";
    sub.textContent="Wpisz adres swojej strony, wybierz zakres testu i uruchom analizę bezpieczeństwa";
    actions.innerHTML="";
  }else if(view==="history"){
    sub.style.display="block";
    sub.textContent="Wszystkie wykonane badania wraz z podglądem raportu HTML i zapisem PDF";
    actions.innerHTML=`<button type="button" class="btn" onclick="openNewScan()">${ICONS.plus} Nowy skan</button>`;
  }else if(view==="settings"){
    sub.style.display="block";
    sub.textContent="Wygląd aplikacji, domyślne parametry badań, stan silnika oraz kopia historii";
    actions.innerHTML="";
  }else if(view==="threats"){
    sub.style.display="block";
    sub.textContent=current?`${cleanHost(current.target)} · kliknij dowolną pozycję, aby poznać szczegóły i instrukcję naprawy`:"Brak aktywnego skanu";
    actions.innerHTML=current?`<button type="button" class="btn ghost" onclick="window.print()">Eksport PDF</button>`:"";
  }else{
    sub.style.display="block";
    sub.textContent=current?`${cleanHost(current.target)} · ostatni skan: ${fmtRelative(current.created_at)}`:"Dodaj pierwszą stronę, aby ocenić jej bezpieczeństwo";
    actions.innerHTML=`
      <button type="button" class="btn ghost" onclick="openNewScan()">${ICONS.plus} Dodaj stronę</button>
      <button type="button" class="btn" id="btn-rescan" onclick="openNewScan(current?current.target:'')">${ICONS.refresh} Skanuj ponownie</button>`;
  }
}

function render(){
  updateChrome();
  const v=$("#view");
  if(view==="scan")return renderNewScan(v);
  if(view==="history")return renderHistory(v);
  if(view==="settings")return renderSettings(false);
  if(!current){
    v.innerHTML=`<div class="empty">
      <b style="font-size:17px;color:var(--fg);display:block;margin-bottom:6px">Witaj w ${APP_SHORT}!</b>
      <div style="font-size:12.5px;color:var(--muted);max-width:600px;margin:0 auto 14px">${esc(APP_FULL)}</div>
      <div class="guide-steps">
        <div class="guide-step"><span class="step-num">1</span><b>Uruchom Nowy skan</b><span>Podaj adres swojej strony i wybierz poziom testu</span></div>
        <div class="guide-step"><span class="step-num">2</span><b>Sprawdź Pulpit</b><span>Ocenimy ryzyko i odrzucimy fałszywe alarmy</span></div>
        <div class="guide-step"><span class="step-num">3</span><b>Napraw Zagrożenia</b><span>Otrzymasz jasną instrukcję i wiadomość dla informatyka</span></div>
      </div>
      <div style="margin-top:22px"><button type="button" class="btn" onclick="openNewScan()">${ICONS.plus} Przejdź do pierwszego skanu</button></div>
    </div>`;
    return;
  }
  if(view==="dash")return renderDash(v);
  if(view==="threats")return renderThreats(v);
  if(view==="detail")return renderDetail(v,detailIdx);
}

function buildRiskConic(high,med,low){
  const total=high+med+low;
  if(!total)return "conic-gradient(#22a74b 0 100%)";
  const a=(high/total)*100, b=a+(med/total)*100;
  return `conic-gradient(#e02d30 0 ${a.toFixed(1)}%, #f08a24 ${a.toFixed(1)}% ${b.toFixed(1)}%, #dfb319 ${b.toFixed(1)}% 100%)`;
}

/* PULPIT: statystyki + priorytet #1 + rozkład kategorii (bez duplikowania pełnej listy zagrożeń) */
function renderDash(v){
  const r=current.real, n=r.length;
  const high=r.filter(f=>f.tier==="high").length;
  const med=r.filter(f=>f.tier==="medium").length;
  const low=r.filter(f=>f.tier==="low").length;
  const level=n===0?["Bezpieczny","nie znaleziono luk"]
    :high>0?["Wysoki","wymaga uwagi"]
    :med>0?["Średni","warto naprawić"]
    :["Niski","tylko drobne uwagi"];
  const hist=(current.history||[]).slice(-6);
  const maxH=Math.max(1,...hist.map(x=>x.real));
  const barsHtml=hist.length
    ? hist.map(x=>`<i style="height:${Math.max(18,Math.round((x.real/maxH)*100))}%" title="Kliknij, aby otworzyć skan #${x.id} (${esc(cleanHost(x.target))}) — ${x.real} zagrożeń" onclick="openScan(${x.id})"></i>`).join("")
    : `<i style="height:22%"></i>`;

  /* Grupowanie zagrożeń wg kategorii (kliknięcie otwiera zakładkę Zagrożenia z filtrem kategorii) */
  const tierRank={high:3,medium:2,low:1};
  const catMap={};
  r.forEach(f=>{
    const key=f.category||"other";
    if(!catMap[key])catMap[key]={key,count:0,topTier:f.tier};
    catMap[key].count++;
    if((tierRank[f.tier]||0)>(tierRank[catMap[key].topTier]||0))catMap[key].topTier=f.tier;
  });
  const cats=Object.values(catMap).sort((a,b)=>(tierRank[b.topTier]-tierRank[a.topTier])||(b.count-a.count));
  const maxCat=Math.max(1,...cats.map(c=>c.count));

  const first=r[0];
  const spotlightHtml=first?`
    <div class="spotlight">
      <div class="spotlight-top">
        <div class="row-ico lg ${first.tier}">${categoryIcon(first.category)}</div>
        <div style="min-width:0;flex:1">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:4px">
            <span class="badge ${first.tier}">${esc(first.tier_label)}</span>
            <code>${esc(formatPlace(first.path))}</code>
          </div>
          <h4 class="spotlight-title">${esc(first.title)}</h4>
        </div>
      </div>
      <p class="spotlight-desc">${esc(first.description)||"Warto zająć się tym zagrożeniem w pierwszej kolejności."}</p>
      <div class="spotlight-foot">
        <button type="button" class="btn sm" onclick="go('detail',0)">Zobacz szczegóły i instrukcję →</button>
        <a style="font-size:13px;color:var(--blue);cursor:pointer;font-weight:500" onclick="go('threats')">Wszystkie zagrożenia (${n})</a>
      </div>
    </div>`
    :`<div class="empty" style="padding:28px 12px">Świetna wiadomość! Na tej stronie nie wykryto realnych zagrożeń do naprawy.</div>`;

  const catsHtml=cats.length?`<div class="cat-list">
    ${cats.slice(0,5).map(c=>`
      <div class="cat-item" onclick="go('threats','${c.key}')" title="Kliknij, aby zobaczyć zagrożenia z tej kategorii">
        <div class="row-ico sm ${c.topTier}">${categoryIcon(c.key)}</div>
        <div class="cat-item-body">
          <div class="cat-item-row">
            <span class="cat-item-name">${esc(categoryPlainType(c.key))}</span>
            <span class="cat-item-cnt">${pluralPozycje(c.count)}</span>
          </div>
          <div class="cat-track"><div class="cat-fill ${c.topTier}" style="width:${Math.round((c.count/maxCat)*100)}%"></div></div>
        </div>
        <span class="chev">›</span>
      </div>`).join("")}
  </div>`
  :`<div class="empty" style="padding:28px 12px">Brak kategorii problemów dla ostatniego skanu.</div>`;

  v.innerHTML=`
    <div class="cards">
      <div class="card">
        <h4>Poziom ryzyka</h4>
        <div class="risk">
          <div class="ring" style="background:${buildRiskConic(high,med,low)}"><span>${n}</span></div>
          <div>
            <div class="risk-lvl">${level[0]}</div>
            <div class="risk-hint">${level[1]}</div>
          </div>
        </div>
      </div>
      <div class="card">
        <h4>Realne zagrożenia</h4>
        <div class="big" style="color:var(--red)">${n}</div>
        <div class="card-sub">${high} pilne · ${med} ważne · ${low} drobne</div>
      </div>
      <div class="card">
        <h4>Odrzucony szum</h4>
        <div class="big" style="color:var(--green)">${current.noise_count}</div>
        <div class="card-sub">fałszywe alarmy</div>
      </div>
      <div class="card">
        <h4>Historia skanów</h4>
        <div class="bars">${barsHtml}</div>
        <div class="card-sub" style="margin-top:6px;font-size:11.5px">kliknij słupek, aby otworzyć</div>
      </div>
    </div>

    <div class="dash-lower">
      <div class="panel-box">
        <div class="panel-box-head">
          <h3>Od czego zacząć (priorytet #1)</h3>
          ${n?`<a onclick="go('threats')">Pełna lista (${n})</a>`:""}
        </div>
        ${spotlightHtml}
      </div>

      <div class="panel-box">
        <div class="panel-box-head">
          <h3>Problemy według kategorii</h3>
          ${cats.length?`<a onclick="go('threats')">Filtruj w Zagrożeniach</a>`:""}
        </div>
        ${catsHtml}
      </div>
    </div>`;
}

/* ZAGROŻENIA: jedyna, pełna lista wykrytych luk z filtrami i wyszukiwarką */
function renderThreats(v){
  const r=current.real;
  const counts={all:r.length,high:r.filter(f=>f.tier==="high").length,medium:r.filter(f=>f.tier==="medium").length,low:r.filter(f=>f.tier==="low").length};
  const q=threatQuery.trim().toLowerCase();
  const filtered=r.map((f,idx)=>({f,idx})).filter(({f})=>{
    if(threatCategory&&(f.category||"other")!==threatCategory)return false;
    if(threatFilter!=="all"&&f.tier!==threatFilter)return false;
    if(q&&!`${f.title} ${f.name} ${f.path} ${categoryPlainType(f.category)}`.toLowerCase().includes(q))return false;
    return true;
  });
  const pill=(key,label)=>`<button type="button" class="fpill ${threatFilter===key?"on":""}" onclick="setThreatFilter('${key}')">${label} (${counts[key]})</button>`;
  v.innerHTML=`
    <div class="filters">
      <div class="filter-pills">
        ${pill("all","Wszystkie")}
        ${pill("high","Pilne")}
        ${pill("medium","Ważne")}
        ${pill("low","Warto poprawić")}
        ${threatCategory?`<button type="button" class="fpill cat-active" onclick="clearThreatCategory()">Kategoria: ${esc(categoryPlainType(threatCategory))} ×</button>`:""}
      </div>
      <input type="search" class="search-box" placeholder="Szukaj zagrożenia lub ścieżki…" value="${esc(threatQuery)}" oninput="setThreatQuery(this.value)">
    </div>
    <div class="list">
      ${filtered.length?filtered.map(({f,idx})=>threatRow(f,idx)).join(""):'<div class="empty">Brak zagrożeń pasujących do wybranych kryteriów.</div>'}
    </div>`;
}

function setThreatFilter(k){threatFilter=k;renderThreats($("#view"))}
function clearThreatCategory(){threatCategory="";renderThreats($("#view"))}
function setThreatQuery(val){threatQuery=val;renderThreats($("#view"))}

/* NOWY SKAN: dedykowany 3-krokowy kreator uruchomienia skanu */
function renderNewScan(v){
  const mode=MODE_META[scanDraft.mode]?scanDraft.mode:"baseline";
  const meta=MODE_META[mode];
  v.innerHTML=`
    <div class="scan-card">
      <form id="form" autocomplete="off">
        <input type="hidden" id="mode" value="${mode}">

        <div class="step-label"><span class="step-num">1</span> Wpisz adres strony internetowej</div>
        <div class="url-row">
          <input type="text" id="url" value="${esc(scanDraft.url)}" placeholder="np. mojafirma.pl, https://sklep.pl albo localhost:3000" spellcheck="false" required oninput="scanDraft.url=this.value">
        </div>

        <div class="step-label"><span class="step-num">2</span> Wybierz rodzaj badania</div>
        <div class="mode-grid">
          <button type="button" class="mode-card ${mode==="baseline"?"on":""}" onclick="selectScanMode('baseline')">
            <div class="mode-card-top"><b>Szybki przegląd</b><span class="mode-tag safe">Bezpieczny · ~2 min</span></div>
            <p>Ogląda stronę jak zwykły użytkownik. Sprawdza zabezpieczenia, certyfikat i ustawienia — niczego nie atakuje.</p>
          </button>
          <button type="button" class="mode-card ${mode==="focused"?"on":""}" onclick="selectScanMode('focused')">
            <div class="mode-card-top"><b>Test głównych luk</b><span class="mode-tag med">Kontrolowany atak · ~10 min</span></div>
            <p>Sprawdza najważniejsze słabe punkty: formularze, bazę danych, prywatne pliki i niebezpieczne przekierowania.</p>
          </button>
          <button type="button" class="mode-card ${mode==="full"?"on":""}" onclick="selectScanMode('full')">
            <div class="mode-card-top"><b>Pełny test ataku</b><span class="mode-tag hard">Pełny atak · ~25 min</span></div>
            <p>Wykonuje kompletny zestaw symulowanych ataków na każdą znalezioną podstronę i formularz.</p>
          </button>
        </div>

        <div class="attack-preview ${meta.level}">
          ${meta.level==="safe"?ICONS.info:ICONS.shield}
          <div><b>${esc(meta.previewTitle)}</b>${esc(meta.previewBody)}</div>
        </div>

        <div class="opts ${mode!=="baseline"?"show":""}">
          <label class="check-line">
            <input type="checkbox" id="ajax" ${scanDraft.ajax?"checked":""} onchange="scanDraft.ajax=this.checked">
            <span><b>Zbadaj też dynamiczne zakładki strony</b> <span class="check-detail">(otwiera stronę w ukrytej przeglądarce i klika przyciski — przydatne dla nowoczesnych aplikacji, wydłuża czas badania o kilka minut)</span></span>
          </label>
        </div>

        <div class="step-label"><span class="step-num">3</span> Potwierdzenie zgody i start</div>
        <div class="consent-box">
          <label class="check-line">
            <input type="checkbox" id="consent" ${scanDraft.consent?"checked":""} onchange="scanDraft.consent=this.checked" required>
            <span><b>Potwierdzam, że ta strona należy do mnie albo mam zgodę jej właściciela</b> <span class="check-detail">${esc(meta.consentDetail)}</span></span>
          </label>
        </div>

        <div class="submit-bar">
          <button class="${meta.btnClass}" id="go" type="submit">${esc(meta.btnText)}</button>
        </div>
      </form>
    </div>`;

  $("#form").onsubmit=submitScanForm;
}

function selectScanMode(mode){
  scanDraft.mode=mode;
  renderNewScan($("#view"));
}

async function submitScanForm(e){
  e.preventDefault();
  if(!$("#consent").checked){
    setMsg("err","Zaznacz najpierw pole zgody w kroku 3, aby potwierdzić, że możesz skanować tę stronę.");
    return;
  }
  try{
    const payload={
      url:$("#url").value,
      mode:scanDraft.mode,
      consent:true,
      ajax:!!scanDraft.ajax,
    };
    if(prefs.spiderMin>0)payload.spider_minutes=prefs.spiderMin;
    if(prefs.scanMin>0)payload.max_scan_minutes=prefs.scanMin;
    await api("/api/scan",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    poll();
  }catch(err){setMsg("err",esc(err.message))}
}

/* SZCZEGÓŁY ZAGROŻENIA */
function copyDevMessage(i){
  const f=current&&current.real[i];
  if(!f)return;
  const lines=[
    `Cześć, przeskanowałem stronę ${cleanHost(current.target)} w systemie ${APP_SHORT} i wykryto problem bezpieczeństwa (${f.tier_label}):`,
    ``,
    `Problem: ${f.title}`,
    `Gdzie: ${f.uri||f.path}${f.param?` (parametr: ${f.param})`:""}`,
    `Nazwa techniczna: ${f.name}${f.cwe?` (CWE-${f.cwe})`:""}`,
    f.owasp&&f.owasp!=="-"?`Kategoria OWASP: ${f.owasp}`:null,
    ``,
    `Zalecane rozwiązanie:`,
    f.solution||"Sprawdź konfigurację zabezpieczeń dla wskazanego adresu.",
  ].filter(x=>x!==null).join("\n");
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(lines).then(()=>setMsg("ok","Skopiowano gotową wiadomość — możesz ją teraz wkleić w mailu lub na czacie dla informatyka."));
  }else{
    prompt("Skopiuj poniższą wiadomość dla informatyka:",lines);
  }
}

function renderDetail(v,i){
  const f=current.real[i];
  if(!f){go("threats");return}
  const channel=formatChannelHuman(f);
  const impacts=categoryImpacts(f.category);
  const confPct=f.confidence_pct||75;
  const steps=categoryPlainSteps(f.category,f.solution);
  const subLine=`${categoryPlainType(f.category)} · ${channel}`;
  const openFix=!!prefs.autoFix;

  v.innerHTML=`
    <div class="crumb">
      <button type="button" onclick="go('threats')">Zagrożenia</button>
      <span>/</span>
      <b>${esc(f.title)}</b>
    </div>

    <div class="detail-head">
      <div class="row-ico lg ${f.tier}">${categoryIcon(f.category)}</div>
      <div class="detail-head-text">
        <h2>${esc(f.title)}</h2>
        <span class="detail-sub">${esc(subLine)}</span>
      </div>
      <span class="badge ${f.tier}">${esc(f.tier_label)}</span>
    </div>

    <div class="detail-grid">
      <!-- Miejsce zarezerwowane na przyszłą animację prezentującą zagrożenie -->
      <div class="anim-placeholder" id="threat-animation-slot" data-category="${esc(f.category||"other")}" data-rule="${esc(f.rule_id||"")}">
        <div class="anim-caption-top">Zobacz, jak to działa</div>
        <div class="anim-center">
          <button type="button" class="anim-play" onclick="onAnimPlaceholderClick()" aria-label="Odtwórz animację zagrożenia">
            ${ICONS.play}
          </button>
          <div class="anim-note" id="anim-note">Tutaj w przyszłości pojawi się krótka, obrazowa animacja pokazująca krok po kroku, jak działa to zagrożenie.</div>
        </div>
        <div class="anim-time">0:12</div>
      </div>

      <div class="det-card">
        <h4>Szczegóły wykrycia</h4>
        <div class="kv"><span class="kv-k">Rodzaj problemu</span><span class="kv-v">${esc(categoryPlainType(f.category))}</span></div>
        <div class="kv"><span class="kv-k">Gdzie wykryto</span><span class="kv-v mono red">${esc(formatPlace(f.path))}</span></div>
        <div class="kv"><span class="kv-k">${f.param?"Pole formularza":"Czego dotyczy"}</span><span class="kv-v">${esc(f.param||f.name)}</span></div>
        <div class="kv"><span class="kv-k">Połączenie</span><span class="kv-v">${esc(channel)}</span></div>
        <div class="kv"><span class="kv-k">Kiedy wykryto</span><span class="kv-v">${esc(fmtRelative(current.created_at))}</span></div>
        <div class="conf-block">
          <div class="conf-head">
            <span class="kv-k">Pewność wykrycia <span style="font-size:11.5px">(${confidenceLabelHuman(confPct)})</span></span>
            <span class="conf-pct">${confPct}%</span>
          </div>
          <div class="conf-track"><div class="conf-fill" style="width:${confPct}%"></div></div>
        </div>
      </div>
    </div>

    <div class="impacts">
      ${impacts.map(([ico,txt])=>`<span class="impact-pill">${ICONS[ico]||ICONS.shield}<span>${esc(txt)}</span></span>`).join("")}
    </div>

    <div class="fix-banner">
      <div class="fix-top">
        <div class="fix-left">
          <div class="fix-ico">${ICONS.check}</div>
          <div>
            <div class="fix-kicker">Zalecane działanie</div>
            <div class="fix-title">Jak to naprawić</div>
          </div>
        </div>
        <button type="button" class="btn" id="toggle-fix-btn" onclick="toggleFixBody()">${openFix?"Ukryj instrukcję ↑":"Pokaż instrukcję →"}</button>
      </div>

      <div class="fix-body ${openFix?"open":""}" id="fix-body">
        <div class="fix-grid">
          <div class="fix-box">
            <h5>W prostych słowach — na czym polega problem?</h5>
            <p>${esc(f.description)||"Skaner wykrył ustawienie strony, które warto poprawić, aby zwiększyć bezpieczeństwo odwiedzających."}</p>
          </div>
          <div class="fix-box">
            <h5>Co warto zrobić krok po kroku</h5>
            <ol class="fix-steps">${steps.map(s=>`<li>${esc(s)}</li>`).join("")}</ol>
          </div>
        </div>

        <div class="fix-actions-row">
          <span style="font-size:12.5px;color:var(--green-text)">Nie wprowadzasz zmian samodzielnie? Wyślij gotowy opis do osoby od strony:</span>
          <button type="button" class="btn ghost sm" onclick="copyDevMessage(${i})">${ICONS.copy} Kopiuj wiadomość dla informatyka</button>
        </div>

        <details class="tech-details" ${prefs.showTech?"open":""}>
          <summary>Szczegóły techniczne (dla programisty / administratora)</summary>
          <div class="tech-meta">
            <span class="tech-chip">Alert: ${esc(f.name)}</span>
            <span class="tech-chip">Wystąpień: ${f.occurrences}</span>
            <span class="tech-chip">Ryzyko: ${esc(f.severity)}</span>
            <span class="tech-chip">Pewność: ${esc(f.confidence)}</span>
            ${f.cwe?`<span class="tech-chip">CWE-${f.cwe}</span>`:""}
            ${f.owasp&&f.owasp!=="-"?`<span class="tech-chip">${esc(f.owasp)}</span>`:""}
          </div>
          ${f.solution?`<p style="margin:10px 0 0;font-size:12.5px;color:var(--muted-strong)"><b>Zalecenie techniczne:</b> ${esc(f.solution)}</p>`:""}
          ${(f.attack||f.evidence)?`<pre class="evidence-pre">${f.attack?"Wysłana próba: "+esc(f.attack)+"\n":""}${f.evidence?"Odpowiedź serwera: "+esc(f.evidence):""}</pre>`:""}
        </details>
      </div>
    </div>`;
}

function onAnimPlaceholderClick(){
  const n=$("#anim-note");
  if(n)n.classList.toggle("show");
}
function toggleFixBody(){
  const b=$("#fix-body"), btn=$("#toggle-fix-btn");
  if(!b)return;
  const open=b.classList.toggle("open");
  btn.textContent=open?"Ukryj instrukcję ↑":"Pokaż instrukcję →";
}

/* HISTORIA I RAPORTY: połączona zakładka (zero duplikowania listy skanów i raportów) */
async function renderHistory(v){
  const list=await api("/api/scans");
  v.innerHTML=`
    <div class="section-head" style="margin-top:6px">
      <h2><span>Wykonane skany i raporty</span><small>${list.length}</small></h2>
    </div>
    <div class="list">
      ${list.length?list.map(s=>`
        <div class="row" onclick="openScan(${s.id})">
          <div class="row-ico ${s.real?"high":"neutral"}">${ICONS.globe}</div>
          <div class="t">
            <b>${esc(cleanHost(s.target))}${current&&current.id===s.id?' <span style="font-size:11.5px;font-weight:600;color:var(--blue)">(aktywny)</span>':""}</b>
            <span class="row-sub">Skan #${s.id} · wykonano: ${esc(fmtRelative(s.created_at))}</span>
          </div>
          <span class="badge ${s.real?"high":"ok"}">${s.real?`${s.real} do naprawy`:"Bezpieczna"}</span>
          <div class="row-actions" onclick="event.stopPropagation()">
            <a class="btn ghost sm" href="/api/scans/${s.id}/report.html" target="_blank" title="Otwórz pełny raport HTML">HTML</a>
            <button class="btn ghost sm" type="button" onclick="printScan(${s.id})" title="Zapisz jako PDF / Drukuj">PDF</button>
            <button class="btn del" type="button" onclick="deleteScan(event,${s.id})">Usuń</button>
          </div>
        </div>`).join(""):'<div class="empty">Brak zapisanych skanów. Przejdź do zakładki <b>Nowy skan</b>, aby wykonać pierwsze badanie.</div>'}
    </div>`;
}

async function printScan(id){
  await load(id);
  go("dash");
  setTimeout(()=>window.print(),150);
}

/* USTAWIENIA: natychmiastowe renderowanie bez czekania na Docker */
function statusRowsHtml(st){
  if(!st){
    return `
      <div class="set-row"><div>Program Docker<span class="set-row-sub">Sprawdzanie w tle…</span></div><span class="badge medium">…</span></div>
      <div class="set-row"><div>Praca w tle<span class="set-row-sub">Włącza się samoczynnie przy starcie skanu</span></div><span class="badge medium">…</span></div>
      <div class="set-row"><div>Moduł testów (OWASP ZAP)<span class="set-row-sub">Zestaw sprawdzonych testów bezpieczeństwa</span></div><span class="badge medium">…</span></div>`;
  }
  return `
    <div class="set-row">
      <div>Program Docker<span class="set-row-sub">${st.docker_path?esc(st.docker_path):"Wymagany do uruchamiania skanera na żywo"}</span></div>
      <span class="badge ${st.docker_found?"ok":"high"}">${st.docker_found?"Zainstalowany":"Nie znaleziono"}</span>
    </div>
    <div class="set-row">
      <div>Praca w tle<span class="set-row-sub">Włącza się samoczynnie przy starcie skanu</span></div>
      <span class="badge ${st.docker_running?"ok":"medium"}">${st.docker_running?"Działa":"Uśpiony"}</span>
    </div>
    <div class="set-row">
      <div>Moduł testów (OWASP ZAP)<span class="set-row-sub">Zestaw sprawdzonych testów bezpieczeństwa</span></div>
      <span class="badge ${st.zap_image_ready?"ok":"medium"}">${st.zap_image_ready?"Gotowy":"Pobierze się sam"}</span>
    </div>`;
}

function dbRowsHtml(st){
  return `
    <div class="set-row">
      <div>Zapisane skany w bazie<span class="set-row-sub">Łącznie przeanalizowanych alertów: ${st?st.findings_count:"…"}</span></div>
      <span class="badge ok">${st?st.scans_count:"…"}</span>
    </div>
    <div class="set-row">
      <div>Plik bazy danych<span class="set-row-sub">Lokalizacja historii skanowania</span></div>
      <code>${esc(st?st.db_path:"scans.db")}</code>
    </div>`;
}

async function fetchStatusAsync(force=false){
  if(statusLoading||(cachedStatus&&!force))return;
  statusLoading=true;
  try{
    cachedStatus=await api("/api/status");
    const eng=$("#set-engine-rows");
    if(eng)eng.innerHTML=statusRowsHtml(cachedStatus);
    const dbBox=$("#set-db-rows");
    if(dbBox)dbBox.innerHTML=dbRowsHtml(cachedStatus);
  }catch(_){
  }finally{
    statusLoading=false;
  }
}

function renderSettings(forceStatus=false){
  const v=$("#view");
  const seg=(group,val,items)=>`<div class="seg">${items.map(([k,lbl])=>
    `<button type="button" class="${val===k?"on":""}" onclick="setPref('${group}','${k}')">${lbl}</button>`
  ).join("")}</div>`;
  const sw=(key,checked,extra="")=>`<label class="switch"><input type="checkbox" ${checked?"checked":""} onchange="togglePref('${key}',this.checked)" ${extra}><span></span></label>`;

  const notifSupported="Notification" in window;
  const notifDenied=notifSupported&&Notification.permission==="denied";

  v.innerHTML=`
    <div class="settings-grid" style="margin-top:8px">
      <div class="set-card">
        <h3>Wygląd i wygoda</h3>
        <div class="sub">Dopasuj kolorystykę i sposób prezentacji wyników</div>

        <div class="set-row">
          <div>Motyw kolorystyczny<span class="set-row-sub">Tryb ciemny mniej męczy oczy wieczorem</span></div>
          ${seg("theme",prefs.theme,[["light","Jasny"],["dark","Ciemny"],["system","Systemowy"]])}
        </div>

        <div class="set-row">
          <div>Rozwijaj instrukcję naprawy automatycznie<span class="set-row-sub">Od razu pokazuje kroki naprawy po otwarciu zagrożenia</span></div>
          ${sw("autoFix",prefs.autoFix)}
        </div>

        <div class="set-row">
          <div>Szczegóły techniczne otwarte domyślnie<span class="set-row-sub">Przydatne dla programistów — pokazuje CWE, OWASP i dowód</span></div>
          ${sw("showTech",prefs.showTech)}
        </div>
      </div>

      <div class="set-card">
        <h3>Domyślne opcje badania i powiadomienia</h3>
        <div class="sub">Ustawienia stosowane automatycznie w zakładce Nowy skan</div>

        <div class="set-row">
          <div>Domyślny rodzaj badania<span class="set-row-sub">Na start polecamy bezpieczny Szybki przegląd</span></div>
          <select class="set-select" onchange="setPref('mode',this.value)">
            <option value="baseline" ${prefs.mode==="baseline"?"selected":""}>Szybki przegląd (bez ataków)</option>
            <option value="focused" ${prefs.mode==="focused"?"selected":""}>Test głównych luk</option>
            <option value="full" ${prefs.mode==="full"?"selected":""}>Pełny test ataku</option>
          </select>
        </div>

        <div class="set-row">
          <div>Dynamiczne zakładki (AJAX)<span class="set-row-sub">Dla nowoczesnych sklepów i aplikacji (React, Angular)</span></div>
          ${sw("ajax",prefs.ajax)}
        </div>

        <div class="set-row">
          <div>Limit szukania podstron<span class="set-row-sub">Ile maksymalnie minut skaner zbiera linki na stronie</span></div>
          <select class="set-select" onchange="setPref('spiderMin',Number(this.value))">
            <option value="0" ${prefs.spiderMin===0?"selected":""}>Domyślny (2 min)</option>
            <option value="1" ${prefs.spiderMin===1?"selected":""}>Szybki (1 min)</option>
            <option value="3" ${prefs.spiderMin===3?"selected":""}>Dokładniejszy (3 min)</option>
            <option value="5" ${prefs.spiderMin===5?"selected":""}>Bardzo dokładny (5 min)</option>
          </select>
        </div>

        <div class="set-row">
          <div>Limit czasu testów aktywnych<span class="set-row-sub">Dotyczy trybów z kontrolowanym lub pełnym atakiem</span></div>
          <select class="set-select" onchange="setPref('scanMin',Number(this.value))">
            <option value="0" ${prefs.scanMin===0?"selected":""}>Domyślny (15 min)</option>
            <option value="5" ${prefs.scanMin===5?"selected":""}>Krótki (5 min)</option>
            <option value="10" ${prefs.scanMin===10?"selected":""}>Średni (10 min)</option>
            <option value="20" ${prefs.scanMin===20?"selected":""}>Długi (20 min)</option>
            <option value="30" ${prefs.scanMin===30?"selected":""}>Wyczerpujący (30 min)</option>
          </select>
        </div>

        <div class="set-row">
          <div>Dźwięk po zakończeniu skanu<span class="set-row-sub">Delikatny dźwięk, gdy badanie dobiegnie końca (<a href="javascript:void(0)" onclick="playDoneSound()" style="color:var(--blue)">odsłuchaj</a>)</span></div>
          ${sw("sound",prefs.sound)}
        </div>

        <div class="set-row">
          <div>Powiadomienie na pulpicie<span class="set-row-sub">${notifDenied?"Zablokowane w ustawieniach przeglądarki":"Pokaże dymek systemowy po zakończeniu badania"}</span></div>
          ${sw("notify",prefs.notify,notifDenied?"disabled":"")}
        </div>
      </div>

      <div class="set-card">
        <h3>Silnik skanowania na Twoim komputerze</h3>
        <div class="sub">Wszystkie testy uruchamiają się automatycznie w środowisku Docker</div>
        <div id="set-engine-rows">${statusRowsHtml(cachedStatus)}</div>
        <div class="set-actions">
          <button type="button" class="btn sm" id="btn-start-docker" onclick="startDockerNow()">Uruchom i przygotuj silnik</button>
        </div>
      </div>

      <div class="set-card">
        <h3>Dane i historia skanów</h3>
        <div class="sub">Wszystkie wyniki przechowywane są lokalnie wyłącznie na Twoim komputerze</div>
        <div id="set-db-rows">${dbRowsHtml(cachedStatus)}</div>
        <div class="set-actions">
          <a class="btn ghost sm" href="/api/scans/export" download="agentguard-historia-skanow.json">Pobierz kopię (JSON)</a>
          <button type="button" class="btn ghost sm" onclick="resetPrefs()">Przywróć ustawienia</button>
          <button type="button" class="btn del" onclick="clearAllHistory()">Wyczyść historię</button>
        </div>
      </div>
    </div>`;

  fetchStatusAsync(forceStatus);
}

function setPref(key,val){
  prefs[key]=val;
  persistPrefs();
  if(key==="theme")applyAppearance();
  if(key==="mode")scanDraft.mode=val;
  renderSettings(false);
  setMsg("ok","Zapisano ustawienie.");
}

async function togglePref(key,checked){
  if(key==="notify"&&checked&&"Notification" in window){
    if(Notification.permission==="default"){
      const perm=await Notification.requestPermission();
      if(perm!=="granted"){
        prefs.notify=false;
        persistPrefs();
        renderSettings(false);
        setMsg("err","Przeglądarka nie udzieliła zgody na powiadomienia.");
        return;
      }
    }else if(Notification.permission==="denied"){
      prefs.notify=false;
      persistPrefs();
      renderSettings(false);
      return;
    }
  }
  prefs[key]=!!checked;
  if(key==="ajax")scanDraft.ajax=!!checked;
  persistPrefs();
  if(key==="sound"&&checked)playDoneSound();
  setMsg("ok","Zapisano ustawienie.");
}

function resetPrefs(){
  if(!confirm("Przywrócić domyślne ustawienia wyglądu i skanowania?"))return;
  prefs={...DEFAULT_PREFS};
  scanDraft.mode=prefs.mode;
  scanDraft.ajax=prefs.ajax;
  persistPrefs();
  applyAppearance();
  renderSettings(false);
  setMsg("ok","Przywrócono domyślne ustawienia aplikacji.");
}

async function clearAllHistory(){
  if(!confirm("Czy na pewno chcesz usunąć CAŁĄ historię wykonanych skanów? Tej operacji nie można cofnąć."))return;
  try{
    const res=await api("/api/scans",{method:"DELETE"});
    current=null;
    cachedStatus=null;
    setMsg("ok",`Wyczyszczono historię (usunięto skanów: ${res.deleted_count}).`);
    renderSettings(true);
    updateChrome();
  }catch(err){setMsg("err",esc(err.message))}
}

async function startDockerNow(){
  const btn=$("#btn-start-docker");
  if(btn)btn.disabled=true;
  setMsg("info",'<span class="spin"></span><span>Uruchamiam Docker Desktop i przygotowuję silnik skanujący…</span>');
  try{
    cachedStatus=await api("/api/docker/start",{method:"POST"});
    setMsg("ok","Wszystko gotowe! Silnik skanujący działa poprawnie.");
    renderSettings(false);
  }catch(err){
    setMsg("err",esc(err.message));
    if(btn)btn.disabled=false;
  }
}

async function deleteScan(e,id){
  e.stopPropagation();
  const target=e.currentTarget.closest(".row").querySelector("b").textContent.replace(/\s*\(aktywny\)$/,"");
  if(!confirm(`Czy na pewno chcesz usunąć z historii skan #${id} dla strony ${target}?`))return;
  try{
    await api("/api/scans/"+id,{method:"DELETE"});
    if(current&&current.id===id){
      const left=await api("/api/scans");
      current=left.length?await api("/api/scans/"+left[0].id):null;
    }
    setMsg("ok",`Usunięto skan #${id} z historii.`);
    render();
  }catch(err){setMsg("err",esc(err.message))}
}

async function openScan(id){
  await load(id);
  go("dash");
}

init();
</script>
</body>
</html>
"""
