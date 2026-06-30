# -*- coding: utf-8 -*-
"""
painel.py — Painel do Corretor (NiceGUI)
Estilo amigável (cards macios, caloroso) com a paleta Sense.Co.
Dark mode = acento rosa · Light mode = acento verde. Lime no hero do Sapo do Dia.
Sem emoji de sapo. Dados SQLite (db.py), cálculos (calculos.py).

Rodar:  python painel.py
"""
from datetime import date, datetime
from pathlib import Path

from nicegui import ui, app

import db
import calculos as calc
from calculos import formatar_brl, formatar_data

BASE = Path(__file__).parent
db.init_db()
app.add_static_files("/static", str(BASE / "static"))

STATUS = {"a_fazer": "A fazer", "em_andamento": "Em andamento",
          "agendado": "Agendado", "feito": "Feito"}
STATUS_EMOJI = {"a_fazer": "📋", "em_andamento": "⚙️", "agendado": "📅", "feito": "✅"}
CATEGORIAS = ["B2C", "B2B/Empresas", "Criativos", "Follow-up", "Operacional", "Apoio time"]
OPERADORAS = ["Blue Med", "Allcare", "Trasmontano", "Ana Costa", "Santa Saúde", "Outra"]
TIPOS = {"PF": "PF (pessoa física)", "Adesao": "Adesão", "PME": "PME (empresa)"}
PRIOS = ["A", "B", "C", "D", "E"]


def fala_foco(pct):
    if pct <= 0:
        return "Bora começar! A primeira comissão tá esperando você dar o primeiro passo hoje. 💪"
    if pct < 0.25:
        return "Tá no começo do caminho. Engole essa tarefa difícil cedo que o resto do dia anda sozinho!"
    if pct < 0.50:
        return "Pegando ritmo! Cada contato te aproxima da meta. Continua firme. 🔥"
    if pct < 0.75:
        return "Mais da metade do caminho! A consistência tá aparecendo nos números. 👏"
    if pct < 1.0:
        return "Reta final rumo aos 100k! Falta pouquinho pra estourar a meta. 🚀"
    if pct < 1.2:
        return "META BATIDA! 🎉 Agora é mira na supermeta, fenômeno!"
    return "SUPERMETA alcançada! Você é uma máquina de vender. 🏆"


def saudacao():
    h = datetime.now().hour
    return "Bom dia" if h < 12 else "Boa tarde" if h < 18 else "Boa noite"


_DIAS = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
_MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
          "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def data_pt(d):
    return f"{_DIAS[d.weekday()]}, {d.day:02d} de {_MESES[d.month - 1]} de {d.year}"


# ===========================================================================
# TEMA
# ===========================================================================
def tema_atual() -> str:
    return app.storage.user.get("theme", "light")


def alternar_tema():
    app.storage.user["theme"] = "light" if tema_atual() == "dark" else "dark"
    ui.navigate.reload()


def cores_chart():
    if tema_atual() == "dark":
        return dict(prim="#FF5E93", sec="#E5FB52", text="#EEF2EE", muted="#8C968F",
                    grid="rgba(255,255,255,.07)", track="rgba(255,255,255,.08)",
                    series=["#FF5E93", "#E5FB52", "#F5A623"])
    return dict(prim="#1E9E4A", sec="#D81E5B", text="#16241C", muted="#5B6660",
                grid="rgba(0,0,0,.06)", track="rgba(0,0,0,.05)",
                series=["#1E9E4A", "#D81E5B", "#F5A623"])


def head():
    ui.add_head_html('<link rel="preconnect" href="https://fonts.googleapis.com">')
    ui.add_head_html('<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">')
    ui.add_head_html('<link rel="stylesheet" href="/static/overused.css">')  # fonte da marca p/ o logo Sense.
    ui.add_head_html('<script src="https://mcp.figma.com/mcp/html-to-design/capture.js" async></script>')  # TEMP: export Figma
    ui.add_head_html(f'<script>document.documentElement.dataset.theme="{tema_atual()}";</script>')
    ui.add_head_html("""
<style>
  /* wrapper: voo suave de baixo p/ cima atravessando a tela (translate3d = GPU, sem travar) */
  .money-bubble{ position:fixed; bottom:-160px; z-index:99999; pointer-events:none; user-select:none;
    will-change:transform; animation-name:flyUp; animation-timing-function:linear; animation-fill-mode:forwards; }
  @keyframes flyUp{
    0%{ transform:translate3d(0,0,0); opacity:0; }
    7%{ opacity:1; }
    88%{ opacity:1; }
    100%{ transform:translate3d(var(--drift),-122vh,0); opacity:0; }
  }
  /* inner: bater de asas (vai-e-vem + inclinação) */
  .money-bubble i{ display:block; font-style:normal; will-change:transform;
    animation:flap .85s ease-in-out infinite; }
  @keyframes flap{
    0%,100%{ transform:translateX(-16px) rotate(-13deg); }
    50%{ transform:translateX(16px) rotate(13deg); }
  }
</style>
<script>
  window.chuvaDinheiro = function(n){
    n = n || 20;
    for (let i = 0; i < n; i++){
      const wrap = document.createElement('div');
      wrap.className = 'money-bubble';
      const inner = document.createElement('i');
      inner.textContent = '💸';
      wrap.appendChild(inner);
      const dur = 1.9 + Math.random() * 1.3;
      const delay = Math.random() * 0.7;
      // distribui em colunas espaçadas (com leve jitter) em vez de 100% aleatório, que aglomera
      wrap.style.left = (((i + Math.random() * 0.55) / n) * 92 + 2) + 'vw';
      inner.style.fontSize = (58 + Math.random() * 54) + 'px';   // 58–112px, bem grandões
      wrap.style.animationDuration = dur + 's';
      wrap.style.animationDelay = delay + 's';
      wrap.style.setProperty('--drift', (Math.random() * 44 - 22) + 'vw');
      inner.style.animationDelay = (Math.random() * 0.5) + 's';   // asas dessincronizadas
      document.body.appendChild(wrap);
      setTimeout(() => wrap.remove(), (dur + delay) * 1000 + 400);
    }
  };
</script>
""")
    ui.add_head_html("""
<style>
  :root, [data-theme="light"]{
    --bg:#F1F4F1; --card:#FFFFFF; --soft:#F6F8F6;
    --ink:#16241C; --muted:#5B6660; --faint:#9AA39D;
    --acc:#1E9E4A; --acc2:#178A3F; --acc-ink:#FFFFFF; --acc-soft:rgba(30,158,74,.12);
    --lime:#E5FB52; --lime-d:#B7C931;
    --line:#E7EDE8;
    --shadow:0 2px 14px rgba(20,45,28,.06); --shadow-h:0 14px 34px rgba(20,45,28,.14);
    --hero1:#EAFB6B; --hero2:#CBEE33; --hero-ink:#1B1B1B; --hero-shadow:rgba(30,158,74,.14);
    --c1:rgba(30,158,74,.12); --c2:rgba(183,201,49,.22); --c3:rgba(245,171,0,.16); --c4:rgba(216,30,91,.12);
    --grain:.03;
  }
  [data-theme="dark"]{
    --bg:#0D100E; --card:#181C19; --soft:#141815;
    --ink:#EEF2EE; --muted:#9AA39D; --faint:#69736D;
    --acc:#FF5E93; --acc2:#E0457D; --acc-ink:#1B1B1B; --acc-soft:rgba(255,94,147,.16);
    --lime:#E5FB52; --lime-d:#C9E62F;
    --line:rgba(255,255,255,.08);
    --shadow:0 2px 18px rgba(0,0,0,.45); --shadow-h:0 18px 44px rgba(0,0,0,.55), 0 0 0 1px rgba(255,94,147,.10) inset;
    --hero1:#E5FB52; --hero2:#C2E22B; --hero-ink:#1B1B1B; --hero-shadow:rgba(229,251,82,.16);
    --c1:rgba(110,200,130,.16); --c2:rgba(229,251,82,.18); --c3:rgba(245,171,0,.18); --c4:rgba(255,94,147,.18);
    --grain:.05;
  }
  html,body,.nicegui-content,.q-page{ background:transparent !important; }
  body{ font-family:'Plus Jakarta Sans',sans-serif !important; color:var(--ink);
        background:var(--bg) !important; -webkit-font-smoothing:antialiased; }
  /* textura de grão fixa e sutil, quebra a chapa flat */
  body::before{ content:""; position:fixed; inset:0; z-index:0; pointer-events:none; opacity:var(--grain);
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"); }
  .nicegui-content{ position:relative; z-index:1; }
  .q-page{ padding:0 !important; }
  ::selection{ background:var(--acc); color:var(--acc-ink); }

  .muted{ color:var(--muted); } .mono{ font-variant-numeric:tabular-nums; }
  .disp{ font-family:'Outfit',sans-serif; }

  .side{ background:var(--bg) !important; border-right:1px solid var(--line) !important; }
  .brand{ display:flex; flex-direction:column; align-items:flex-start; gap:4px; margin-bottom:26px; padding:2px 6px; }
  .logo-mark{ font-family:'Overused Grotesk','Plus Jakarta Sans',sans-serif; font-weight:800; font-size:28px;
    letter-spacing:-.03em; color:var(--ink); line-height:1; position:relative; isolation:isolate; display:inline-block; }
  .logo-mark .pin{ position:relative; color:#1B1B1B; }
  .logo-mark .pin::before{ content:""; position:absolute; z-index:-1; left:50%; top:58%;
    transform:translate(-50%,-50%); width:.54em; height:.92em; background:var(--lime); }
  .brand .who{ font-size:12.5px; color:var(--muted); font-weight:600; }
  .navi{ display:flex; align-items:center; gap:12px; padding:12px 14px; border-radius:14px;
    font-weight:600; font-size:14.5px; color:var(--muted); cursor:pointer; text-decoration:none; transition:.16s; }
  .navi .e{ font-size:18px; width:22px; text-align:center; }
  .navi:hover{ background:var(--card); color:var(--ink); }
  .navi:active{ transform:scale(.97); }
  .navi.on{ background:var(--acc); color:var(--acc-ink); box-shadow:0 10px 24px var(--acc-soft); }
  .sidecard{ margin-top:auto; background:var(--card); border-radius:18px; padding:16px 17px; box-shadow:var(--shadow); }
  .sidecard .l{ font-size:11px; color:var(--muted); font-weight:700; text-transform:uppercase; letter-spacing:.04em; }
  .sidecard .v{ font-family:'Outfit',sans-serif; font-size:23px; font-weight:800; margin-top:3px; letter-spacing:-.02em; }
  .sbar{ height:8px; border-radius:99px; background:var(--acc-soft); margin-top:12px; overflow:hidden; }
  .sbar>i{ display:block; height:100%; background:var(--lime); border-radius:99px; }

  .hi{ display:flex; justify-content:space-between; align-items:center; margin-bottom:22px; }
  .hi h1{ font-family:'Outfit',sans-serif; font-size:31px; font-weight:800; letter-spacing:-.025em; line-height:1.05; }
  .hi .sub{ color:var(--muted); font-weight:600; font-size:13.5px; margin-top:3px; }
  .who-pill{ display:flex; align-items:center; gap:10px; background:var(--card); padding:7px 8px 7px 15px;
    border-radius:99px; box-shadow:var(--shadow); }
  .who-pill span{ font-size:12.5px; font-weight:600; color:var(--muted); }
  .who-pill .av{ width:34px; height:34px; border-radius:50%; background:linear-gradient(135deg,var(--acc),var(--lime-d));
    color:#fff; display:grid; place-items:center; font-weight:800; font-size:12.5px; }

  .hero{ background:linear-gradient(135deg,var(--hero1),var(--hero2)); border-radius:28px; padding:32px 36px;
    color:var(--hero-ink); position:relative; overflow:hidden; box-shadow:0 22px 50px var(--hero-shadow); margin-bottom:6px; }
  .hero::before{ content:"⭐"; position:absolute; right:-22px; top:-30px; font-size:230px; line-height:1;
    opacity:.13; transform:rotate(12deg); pointer-events:none; }
  .hero::after{ content:""; position:absolute; left:-80px; bottom:-120px; width:320px; height:320px; border-radius:50%;
    background:radial-gradient(circle,rgba(255,255,255,.45),transparent 70%); pointer-events:none; }
  .hero .tag{ position:relative; display:inline-flex; align-items:center; gap:8px; background:rgba(0,0,0,.12); color:var(--hero-ink);
    padding:7px 14px; border-radius:99px; font-size:12px; font-weight:700; }
  .hero h2{ font-family:'Outfit',sans-serif; position:relative; font-size:29px; font-weight:800; margin:16px 0 9px;
    line-height:1.13; letter-spacing:-.02em; max-width:20ch; }
  .hero p{ position:relative; font-size:15px; font-weight:600; opacity:.8; max-width:56ch; line-height:1.5; }

  .st{ font-family:'Outfit',sans-serif; font-size:15px; font-weight:700; letter-spacing:-.01em;
    margin:32px 2px 16px; display:flex; align-items:center; gap:9px; }
  .st .e{ font-size:17px; }

  .grid{ display:grid; gap:16px; }
  .card{ background:var(--card); border-radius:20px; box-shadow:var(--shadow);
    transition:transform .2s cubic-bezier(.34,1.56,.64,1), box-shadow .2s; }
  .card.hov:hover{ box-shadow:var(--shadow-h); transform:translateY(-3px); }
  .kpi{ padding:18px 19px; }
  .chip{ width:40px; height:40px; border-radius:13px; display:grid; place-items:center; font-size:19px; margin-bottom:13px; }
  .c1{ background:var(--c1); } .c2{ background:var(--c2); } .c3{ background:var(--c3); } .c4{ background:var(--c4); }
  .kpi .l{ font-size:12.5px; color:var(--muted); font-weight:600; }
  .kpi .v{ font-family:'Outfit',sans-serif; font-size:29px; font-weight:800; letter-spacing:-.02em; margin-top:3px; white-space:nowrap; }
  .kpi .v.acc{ color:var(--acc); }
  .kpi.kpi-sm .v{ font-size:22px; }   /* cards estreitos (5 colunas): valor menor p/ caber em 1 linha sem "..." */
  /* card de DESTAQUE preenchido, quebra a monotonia dos KPIs iguais */
  .kpi.feat{ background:linear-gradient(150deg,var(--acc),var(--acc2)); color:#fff; box-shadow:0 16px 38px var(--acc-soft); }
  .kpi.feat .l{ color:rgba(255,255,255,.85); }
  .kpi.feat .chip{ background:rgba(255,255,255,.18); }
  .kpi.feat .v{ color:#fff; }

  .prog{ padding:18px 20px; }
  .prog .top{ display:flex; justify-content:space-between; font-weight:700; font-size:14px; margin-bottom:10px; }
  .prog .top .pc{ color:var(--acc); }
  .pbar{ height:11px; border-radius:99px; background:var(--acc-soft); overflow:hidden; }
  .pbar>i{ display:block; height:100%; background:linear-gradient(90deg,var(--lime-d),var(--lime)); border-radius:99px;
    transition:width .7s cubic-bezier(.22,1,.36,1); }

  .col{ padding:15px 14px; }
  .col h4{ font-size:12.5px; font-weight:700; color:var(--muted); display:flex; justify-content:space-between;
    align-items:center; margin-bottom:12px; padding:0 2px; }
  .col h4 .n{ background:var(--soft); border-radius:99px; padding:2px 9px; font-size:11px; }
  .task{ background:var(--soft); border-radius:13px; padding:11px 12px; margin-bottom:9px; display:flex; gap:9px; align-items:flex-start; }
  .pz{ width:22px; height:22px; border-radius:8px; display:grid; place-items:center; font-size:11px; font-weight:800; color:#fff; flex:none; }
  .task span.txt{ font-size:13px; font-weight:600; line-height:1.32; }
  .ver-mais{ background:transparent !important; box-shadow:none !important; }
  .ver-mais .q-item{ min-height:34px; border-radius:10px; padding:0 8px; color:var(--acc); font-weight:700; }
  .ver-mais .q-item__label{ font-size:12.5px; }
  .ver-mais .q-expansion-item__content{ padding:6px 0 0; }

  .lrow{ display:flex; align-items:center; gap:15px; padding:13px 18px; }
  .lrow + .lrow{ border-top:1px solid var(--line); }

  .q-field__control{ border-radius:12px !important; }
  /* evita corte do texto em campos densos (ex.: "2026-06-10" na Data) */
  .q-field--dense .q-field__control{ min-height:42px !important; }
  .q-field--dense .q-field__native, .q-field--dense .q-field__input{ line-height:1.45 !important; padding-top:2px !important; }
  .q-btn{ border-radius:12px !important; font-weight:700 !important; text-transform:none !important; letter-spacing:0 !important; }
  .btn-acc{ background:var(--acc) !important; color:var(--acc-ink) !important; }
  /* calendário (QDate): os dias são botões ROUND (min-width:3em) — 7 deles estouravam o popup.
     Reduzimos só os botões redondos do calendário; o botão "OK" (não-round) fica intacto. */
  .q-date{ width:auto !important; min-width:300px !important; max-width:96vw !important; box-shadow:none !important; }
  .q-date__calendar{ font-size:13px !important; }
  .q-date .q-btn--round{ min-width:2.3em !important; min-height:2.3em !important;
    width:2.3em !important; height:2.3em !important; font-weight:500 !important; padding:0 !important; }
  .q-date__calendar-days-container{ min-width:0 !important; }
  .q-date__calendar-weekdays > div{ font-weight:600 !important; }
  .note{ background:var(--acc-soft); border-radius:14px; padding:14px 17px; font-size:14px; font-weight:600; }

  @keyframes rise{ from{opacity:0; transform:translateY(9px);} to{opacity:1; transform:none;} }
  .rise{ animation:rise .45s cubic-bezier(.22,1,.36,1) both; }
</style>
""")
    # primary do Quasar = cor da marca por tema (mata o azul padrão em botões flat/selects/ícones)
    ui.colors(primary=("#FF5E93" if tema_atual() == "dark" else "#1E9E4A"))
    # Quasar em dark mode junto com o tema → popups (selects, date picker, dialogs) ficam legíveis
    ui.dark_mode(tema_atual() == "dark")


PRIO_BG = {"A": "var(--acc)", "B": "#F59E0B", "C": "#B7C931", "D": "#7E8A82", "E": "var(--faint)"}


# ===========================================================================
# COMPONENTES
# ===========================================================================
def page_shell(active: str):
    head()
    with ui.left_drawer(fixed=True).classes("side").props("width=246 bordered").style("padding:22px 16px"):
        ui.html('<div class="brand"><div class="logo-mark">Sense<span class="pin">.</span></div>'
                '<div class="who">Olá, Vinícius!</div></div>')
        for nome, rota, emoji in [("Hoje", "/", "🌅"), ("Tarefas", "/tarefas", "✅"),
                                  ("Vendas", "/vendas", "💰"), ("Meta & Faturamento", "/meta", "🎯")]:
            on = "on" if nome == active else ""
            ui.html(f'<a href="{rota}" class="navi {on}"><span class="e">{emoji}</span>{nome}</a>')
        acc = calc.faturamento_total(db.listar_vendas())
        meta = db.get_config_float("meta_total", 100000)
        pct = acc / meta * 100 if meta else 0
        ui.html(f'<div class="sidecard"><div class="l">Acumulado</div>'
                f'<div class="v mono">{formatar_brl(acc)}</div>'
                f'<div class="sbar"><i style="width:{min(pct,100):.1f}%"></i></div>'
                f'<div class="muted" style="font-size:11.5px;font-weight:600;margin-top:9px">'
                f'{pct:.1f}% da meta de {formatar_brl(meta)} 🚀</div></div>')
    content = ui.column().classes("rise").style(
        "max-width:1160px;margin:0 auto;padding:26px 34px 56px;gap:0;width:100%")
    return content


def header(container, h1, sub):
    with container:
        with ui.row().classes("hi w-full no-wrap"):
            ui.html(f'<div><h1>{h1}</h1><div class="sub">{sub}</div></div>')
            with ui.row().classes("items-center no-wrap").style("gap:14px"):
                ui.html('<div class="who-pill"><span>Corretor de planos</span><div class="av">VM</div></div>')
                with ui.row().classes("items-center no-wrap toggle-wrap").style(
                        "gap:7px;background:var(--card);padding:6px 13px;border-radius:99px;box-shadow:var(--shadow)"):
                    ui.html('<span style="font-size:14px">☀️</span>')
                    ui.switch(value=(tema_atual() == "dark"),
                              on_change=lambda e: alternar_tema()).props("dense").tooltip("Alternar tema")
                    ui.html('<span style="font-size:14px">🌙</span>')


def sect(container, emoji, nome):
    with container:
        ui.html(f'<div class="st"><span class="e">{emoji}</span>{nome}</div>')


def kpi(emoji, chip, label, valor, accent=False, compact=False, feat=False):
    cls = "v acc" if accent else "v"
    extra = " kpi-sm" if compact else ""
    if feat:
        extra += " feat"
    ui.html(f'<div class="card hov kpi{extra}"><div class="chip {chip}">{emoji}</div>'
            f'<div class="l">{label}</div><div class="{cls} mono">{valor}</div></div>')


def barra(topo, pct, sub):
    p = min(max(pct, 0.0), 1.0) * 100
    ui.html(f'<div class="card prog w-full"><div class="top"><span>{topo}</span>'
            f'<span class="pc mono">{p:.0f}%</span></div>'
            f'<div class="pbar"><i style="width:{p:.1f}%"></i></div>'
            f'<div class="muted" style="font-size:12px;font-weight:600;margin-top:9px">{sub}</div></div>').classes("w-full")


# ===========================================================================
# GRÁFICOS
# ===========================================================================
def chart_gauge(valor, maxv):
    c = cores_chart()
    return {"series": [{
        "type": "gauge", "startAngle": 210, "endAngle": -30, "min": 0, "max": maxv,
        "radius": "100%", "center": ["50%", "70%"],
        "progress": {"show": True, "width": 15, "roundCap": True, "itemStyle": {"color": c["prim"]}},
        "axisLine": {"lineStyle": {"width": 15, "color": [[1, c["track"]]]}},
        "pointer": {"show": False}, "axisTick": {"show": False}, "splitLine": {"show": False},
        "axisLabel": {"distance": -3, "fontSize": 9, "color": c["muted"], "fontFamily": "Plus Jakarta Sans"},
        "anchor": {"show": False}, "title": {"show": False},
        "detail": {"offsetCenter": [0, "-6%"], "fontSize": 25, "fontWeight": "bolder",
                   "fontFamily": "Plus Jakarta Sans", "color": c["text"],
                   ":formatter": "(v) => 'R$ ' + Math.round(v).toLocaleString('pt-BR')"},
        "data": [{"value": round(valor)}]}]}


def chart_bars(labels, valores):
    c = cores_chart()
    return {"grid": {"left": 44, "right": 10, "top": 16, "bottom": 24},
            "xAxis": {"type": "category", "data": labels, "axisLine": {"show": False}, "axisTick": {"show": False},
                      "axisLabel": {"color": c["muted"], "fontFamily": "Plus Jakarta Sans", "fontSize": 11}},
            "yAxis": {"type": "value", "splitLine": {"lineStyle": {"color": c["grid"]}}, "axisLine": {"show": False},
                      "axisTick": {"show": False}, "axisLabel": {"color": c["muted"], "fontFamily": "Plus Jakarta Sans", "fontSize": 10}},
            "series": [{"type": "bar", "data": valores, "barWidth": "52%",
                        "itemStyle": {"borderRadius": [8, 8, 0, 0], "color": c["prim"]}}]}


def chart_donut(nomes, valores):
    c = cores_chart()
    data = [{"value": v, "name": n, "itemStyle": {"color": c["series"][i % 3]}} for i, (n, v) in enumerate(zip(nomes, valores))]
    return {"legend": {"orient": "vertical", "right": 4, "top": "center", "icon": "circle", "itemWidth": 10, "itemHeight": 10,
                       "textStyle": {"color": c["muted"], "fontFamily": "Plus Jakarta Sans", "fontSize": 12}},
            "series": [{"type": "pie", "radius": ["58%", "82%"], "center": ["34%", "50%"],
                        "label": {"show": False}, "labelLine": {"show": False}, "data": data}]}


def chart_linha(labels, real, ideal):
    c = cores_chart()
    return {"grid": {"left": 46, "right": 12, "top": 16, "bottom": 42},
            "legend": {"bottom": 0, "icon": "roundRect", "itemWidth": 14, "itemHeight": 5,
                       "textStyle": {"color": c["muted"], "fontFamily": "Plus Jakarta Sans", "fontSize": 11}},
            "xAxis": {"type": "category", "data": labels, "boundaryGap": False, "axisLine": {"show": False}, "axisTick": {"show": False},
                      "axisLabel": {"color": c["muted"], "fontFamily": "Plus Jakarta Sans", "fontSize": 10}},
            "yAxis": {"type": "value", "splitLine": {"lineStyle": {"color": c["grid"]}}, "axisLine": {"show": False},
                      "axisTick": {"show": False}, "axisLabel": {"color": c["muted"], "fontFamily": "Plus Jakarta Sans", "fontSize": 10}},
            "series": [
                {"type": "line", "name": "Real", "data": real, "smooth": True, "symbol": "none",
                 "lineStyle": {"width": 3, "color": c["prim"]}, "areaStyle": {"color": c["track"]}},
                {"type": "line", "name": "Ideal", "data": ideal, "smooth": True, "symbol": "none",
                 "lineStyle": {"width": 2, "color": c["muted"], "type": "dashed"}}]}


def load():
    tarefas = db.listar_tarefas(); vendas = db.listar_vendas()
    cfg = dict(meta=db.get_config_float("meta_total", 100000), mensal=db.get_config_float("meta_mensal", 15000),
               minima=db.get_config_float("meta_minima", 90000), super=db.get_config_float("meta_super", 120000),
               data_meta=db.get_config_data("data_meta") or date(2027, 1, 19),
               inicio=db.get_config_data("data_inicio") or date.today())
    return tarefas, vendas, cfg


# ===========================================================================
# HOJE
# ===========================================================================
@ui.page("/")
def hoje():
    import pandas as pd
    tarefas, vendas, cfg = load()
    acc = calc.faturamento_total(vendas)
    pct = acc / cfg["meta"] if cfg["meta"] else 0
    hoje_d = date.today()
    c = page_shell("Hoje")
    header(c, f"{saudacao()}, Vinícius! 🌅", data_pt(hoje_d))

    with c:
        sapo = tarefas[tarefas["eh_sapo"] == 1] if not tarefas.empty else tarefas
        foco = sapo.iloc[0]["titulo"] if not sapo.empty else "Defina sua tarefa principal na aba Tarefas"
        ui.html(f'<div class="hero"><span class="tag">⭐ O Sapo do Dia · sua tarefa mais importante</span>'
                f'<h2>{foco}</h2><p>{fala_foco(pct)}</p></div>')

        abertas = int((tarefas["status"] != "feito").sum()) if not tarefas.empty else 0
        feitas_hoje = 0
        if not tarefas.empty:
            conc = pd.to_datetime(tarefas["concluida_em"], errors="coerce")
            feitas_hoje = int(((tarefas["status"] == "feito") & (conc.dt.date == hoje_d)).sum())
        fat_hoje = calc.faturamento_periodo(vendas, hoje_d, hoje_d)

    sect(c, "📊", "Seu dia em números")
    with c:
        with ui.element("div").classes("grid w-full").style("grid-template-columns:repeat(4,1fr)"):
            kpi("📋", "c1", "Tarefas abertas", abertas)
            kpi("✅", "c2", "Feitas hoje", feitas_hoje)
            kpi("💰", "c3", "Faturamento hoje", formatar_brl(fat_hoje))
            kpi("🎯", "c4", "% da meta · 100k", f"{pct*100:.1f}%", feat=True)

    sect(c, "📈", "Progresso das tarefas")
    with c:
        if not tarefas.empty:
            total = len(tarefas); feitas = int((tarefas["status"] == "feito").sum())
            barra(f"{feitas} de {total} tarefas concluídas", feitas / total, "Continue assim — cada tarefa conta! 👏")
        else:
            ui.label("Sem tarefas ainda.").classes("muted")

    sect(c, "🗂️", "Quadro de tarefas")
    with c:
        with ui.element("div").classes("grid w-full").style("grid-template-columns:repeat(4,1fr);align-items:start"):
            for stt in ["a_fazer", "em_andamento", "agendado", "feito"]:
                sub = tarefas[tarefas["status"] == stt] if not tarefas.empty else tarefas
                with ui.element("div").classes("card col"):
                    ui.html(f'<h4><span>{STATUS_EMOJI[stt]} {STATUS[stt]}</span><span class="n">{len(sub)}</span></h4>')
                    if sub.empty:
                        ui.html('<div class="muted" style="font-size:13px;padding:4px 2px">—</div>')
                        continue

                    def render_task(t):
                        marca = "⭐ " if t["eh_sapo"] == 1 else ""
                        ui.html(f'<div class="task"><span class="pz" style="background:{PRIO_BG[t["prioridade"]]}">{t["prioridade"]}</span>'
                                f'<span class="txt">{marca}{t["titulo"]}</span></div>')

                    ordenadas = [t for _, t in sub.sort_values("prioridade").iterrows()]
                    if stt == "a_fazer":
                        render_task(ordenadas[0])
                        extras = ordenadas[1:3]   # até 2 a mais (3 no total)
                        if extras:
                            with ui.expansion(f"Ver mais {len(extras)}").classes("ver-mais").props("dense"):
                                for t in extras:
                                    render_task(t)
                    else:
                        for t in ordenadas:
                            render_task(t)


# ===========================================================================
# TAREFAS
# ===========================================================================
def dialog_data(label, valor_inicial):
    with ui.input(label, value=valor_inicial.isoformat()).props("dense outlined").classes("flex-1") as inp:
        with ui.menu().props("no-parent-event") as menu:
            with ui.date().bind_value(inp):
                with ui.row().classes("justify-end"):
                    ui.button("OK", on_click=menu.close).props("flat dense")
        with inp.add_slot("append"):
            ui.icon("event").on("click", menu.open).classes("cursor-pointer")
    return inp


@ui.page("/tarefas")
def tarefas_page():
    tarefas, vendas, cfg = load()
    c = page_shell("Tarefas")
    header(c, "✅ Tarefas", "Método ABCDE · sua tarefa principal do dia")

    def abrir_nova():
        with ui.dialog() as dlg, ui.element("div").classes("card").style("padding:26px 28px;width:560px;max-width:92vw"):
            ui.html('<div style="font-weight:800;font-size:1.4rem;margin-bottom:16px">Nova tarefa ✏️</div>')
            titulo = ui.input("Título").props("dense outlined").classes("w-full")
            with ui.row().classes("w-full no-wrap").style("gap:10px"):
                prio = ui.select(PRIOS, value="B", label="Prioridade").props("dense outlined").classes("flex-1")
                cat = ui.select(CATEGORIAS, value=CATEGORIAS[0], label="Categoria").props("dense outlined").classes("flex-1")
            with ui.row().classes("w-full no-wrap").style("gap:10px"):
                stt = ui.select({k: v for k, v in STATUS.items()}, value="a_fazer", label="Status").props("dense outlined").classes("flex-1")
                prazo = dialog_data("Prazo", date.today())
            sapo = ui.checkbox("É a tarefa principal do dia ⭐")
            desc = ui.textarea("Descrição (opcional)").props("dense outlined").classes("w-full")

            def salvar():
                if not titulo.value or not titulo.value.strip():
                    ui.notify("O título é obrigatório.", type="warning"); return
                try:
                    pz = date.fromisoformat(prazo.value)
                except (ValueError, TypeError):
                    pz = date.today()
                db.inserir_tarefa(titulo.value.strip(), prio.value, cat.value, pz, desc.value or "", sapo.value, stt.value)
                ui.notify("Tarefa adicionada! 🎉", type="positive"); dlg.close(); ui.navigate.reload()
            with ui.row().classes("justify-end w-full").style("gap:8px;margin-top:8px"):
                ui.button("Cancelar", on_click=dlg.close).props("flat no-caps")
                ui.button("Salvar", on_click=salvar).props("no-caps").classes("btn-acc")
        dlg.open()

    with c:
        with ui.row().classes("w-full justify-end").style("margin-bottom:14px"):
            ui.button("Nova tarefa", icon="add", on_click=abrir_nova).props("no-caps").classes("btn-acc")
        with ui.element("div").classes("card w-full").style("overflow:hidden"):
            if tarefas.empty:
                ui.html('<div class="muted" style="padding:20px">Nenhuma tarefa cadastrada ainda.</div>')
            for _, t in tarefas.sort_values(["prioridade", "ordem_prioridade"]).iterrows():
                tid = int(t["id"])
                with ui.row().classes("lrow items-center no-wrap w-full"):
                    ui.html(f'<span class="pz" style="background:{PRIO_BG[t["prioridade"]]}">{t["prioridade"]}</span>')
                    with ui.column().style("gap:1px;flex:1;min-width:0"):
                        marca = "⭐ " if t["eh_sapo"] == 1 else ""
                        ui.label(f"{marca}{t['titulo']}").style("font-weight:700;font-size:.97rem")
                        ui.html(f'<div class="muted" style="font-size:12px;font-weight:600">{(t["categoria"] or "")} · {formatar_data(t["data_prazo"])}</div>')
                    sel = ui.select({k: v for k, v in STATUS.items()}, value=t["status"]).props("dense outlined").style("width:172px;min-width:172px;flex:none")
                    sel.on("update:model-value", lambda e, i=tid: (db.atualizar_status_tarefa(i, e.args), ui.navigate.reload()))
                    ui.button(icon="star", on_click=lambda i=tid: (db.definir_sapo(i), ui.navigate.reload())).props("flat dense round").tooltip("Tarefa do dia")
                    ui.button(icon="delete", on_click=lambda i=tid: (db.excluir_tarefa(i), ui.navigate.reload())).props("flat dense round").tooltip("Excluir")


# ===========================================================================
# VENDAS
# ===========================================================================
@ui.page("/vendas")
def vendas_page():
    tarefas, vendas, cfg = load()
    c = page_shell("Vendas")
    header(c, "💰 Vendas", "Registro de comissões")

    def abrir_nova():
        with ui.dialog() as dlg, ui.element("div").classes("card").style("padding:26px 28px;width:560px;max-width:92vw"):
            ui.html('<div style="font-weight:800;font-size:1.4rem;margin-bottom:16px">Nova venda 🎉</div>')
            cliente = ui.input("Cliente").props("dense outlined").classes("w-full")
            with ui.row().classes("w-full no-wrap").style("gap:10px"):
                tipo = ui.select({k: v for k, v in TIPOS.items()}, value="PF", label="Tipo").props("dense outlined").classes("flex-1")
                oper = ui.select(OPERADORAS, value=OPERADORAS[0], label="Operadora").props("dense outlined").classes("flex-1")
            with ui.row().classes("w-full no-wrap").style("gap:10px"):
                vidas = ui.number("Vidas", value=1, min=0, format="%d").props("dense outlined").classes("flex-1")
                valor = ui.number("Valor mensal (R$)", value=0, min=0, step=50).props("dense outlined").classes("flex-1")
                dv = dialog_data("Data", date.today())
            obs = ui.input("Observações (opcional)").props("dense outlined").classes("w-full")
            previa = ui.html()

            def atualiza():
                com = calc.calcular_comissao(tipo.value, int(vidas.value or 0), float(valor.value or 0))
                previa.set_content(f'<div class="note">💡 Comissão estimada: <b>{formatar_brl(com)}</b></div>')
            for w in (tipo, vidas, valor):
                w.on("update:model-value", lambda *_: atualiza())
            atualiza()

            def salvar():
                if not cliente.value or not cliente.value.strip():
                    ui.notify("O cliente é obrigatório.", type="warning"); return
                try:
                    d = date.fromisoformat(dv.value)
                except (ValueError, TypeError):
                    d = date.today()
                com = db.inserir_venda(cliente.value.strip(), tipo.value, oper.value, int(vidas.value or 0),
                                       float(valor.value or 0), d, obs.value or "")
                ui.notify(f"Venda registrada! Comissão: {formatar_brl(com)} 🎉", type="positive")
                dlg.close()
                ui.run_javascript("window.chuvaDinheiro(34)")
                ui.timer(2.9, lambda: ui.navigate.reload(), once=True)   # deixa a animação rolar antes do reload
            with ui.row().classes("justify-end w-full").style("gap:8px;margin-top:8px"):
                ui.button("Cancelar", on_click=dlg.close).props("flat no-caps")
                ui.button("Salvar", on_click=salvar).props("no-caps").classes("btn-acc")
        dlg.open()

    with c:
        with ui.row().classes("w-full justify-end").style("margin-bottom:14px"):
            ui.button("Nova venda", icon="add", on_click=abrir_nova).props("no-caps").classes("btn-acc")

    total = calc.faturamento_total(vendas)
    with c:
        with ui.element("div").classes("grid w-full").style("grid-template-columns:repeat(3,1fr)"):
            kpi("💰", "c3", "Faturamento total", formatar_brl(total), feat=True)
            kpi("🧾", "c1", "Vendas registradas", len(vendas))
            kpi("📊", "c2", "Comissão média", formatar_brl(total / len(vendas) if len(vendas) else 0))

    sect(c, "📜", "Histórico de vendas")
    with c:
        with ui.element("div").classes("card w-full").style("overflow:hidden"):
            if vendas.empty:
                ui.html('<div class="muted" style="padding:20px">Nenhuma venda registrada ainda.</div>')
            for _, v in vendas.iterrows():
                vid = int(v["id"])
                with ui.row().classes("lrow items-center no-wrap w-full"):
                    with ui.column().style("gap:2px;flex:2;min-width:0"):
                        ui.label(v["cliente"]).style("font-weight:700;font-size:.97rem")
                        ui.html(f'<div class="muted" style="font-size:12px;font-weight:600">{TIPOS.get(v["tipo_plano"], v["tipo_plano"])} · {v["operadora"]} · {int(v["vidas"])} vidas</div>')
                    ui.html(f'<div class="muted" style="font-size:12.5px;font-weight:600;flex:1;text-align:right">{formatar_data(v["data_venda"])}</div>')
                    ui.html(f'<div class="mono" style="font-weight:800;font-size:1.1rem;flex:1;text-align:right;color:var(--acc)">{formatar_brl(v["comissao_total"])}</div>')
                    ui.button(icon="delete", on_click=lambda i=vid: (db.excluir_venda(i), ui.navigate.reload())).props("flat dense round").tooltip("Excluir")


# ===========================================================================
# META
# ===========================================================================
@ui.page("/meta")
def meta_page():
    tarefas, vendas, cfg = load()
    acc = calc.faturamento_total(vendas)
    hoje_d = date.today()
    ritmo = calc.calcular_ritmo(acc, cfg["meta"], cfg["inicio"], cfg["data_meta"], hoje_d)
    c = page_shell("Meta & Faturamento")
    header(c, "🎯 Meta & Faturamento", f"Rumo a {formatar_brl(cfg['meta'])} até {formatar_data(cfg['data_meta'])}")

    sect(c, "🚀", "Rumo aos 100k")
    with c:
        with ui.element("div").classes("grid w-full").style("grid-template-columns:1fr 1.05fr"):
            with ui.element("div").classes("card").style("padding:10px 10px 0"):
                ui.echart(chart_gauge(acc, cfg["super"])).style("height:238px;width:100%")
            with ui.element("div").classes("card").style("padding:22px 24px"):
                ui.html(f'<div class="muted" style="font-size:12.5px;font-weight:700">Acumulado</div>'
                        f'<div class="mono" style="font-weight:800;font-size:2.7rem;letter-spacing:-.03em;color:var(--acc);line-height:1;margin:4px 0 18px">{formatar_brl(acc)}</div>')
                for rot, alvo in [("🟡 Mínima", cfg["minima"]), ("🎯 Meta", cfg["meta"]), ("🚀 Supermeta", cfg["super"])]:
                    p = min(acc / alvo, 1.0) * 100 if alvo else 0
                    falta = "✓ Atingida!" if acc >= alvo else "Falta " + formatar_brl(max(0, alvo - acc))
                    ui.html(f'<div style="margin-bottom:15px"><div style="display:flex;justify-content:space-between;font-weight:700;font-size:13.5px;margin-bottom:7px">'
                            f'<span>{rot} · {formatar_brl(alvo)}</span><span class="muted mono">{p:.0f}%</span></div>'
                            f'<div class="pbar"><i style="width:{p:.1f}%"></i></div>'
                            f'<div class="muted" style="font-size:11.5px;font-weight:600;margin-top:6px">{falta}</div></div>')

    sect(c, "⏱️", "Seu ritmo")
    with c:
        with ui.element("div").classes("grid w-full").style("grid-template-columns:repeat(4,1fr)"):
            kpi("💵", "c2", "Acumulado", formatar_brl(acc))
            kpi("📐", "c1", "Ideal hoje", formatar_brl(ritmo["ideal"]))
            kpi("⚖️", "c3", "Diferença", formatar_brl(ritmo["diferenca"]), accent=ritmo["diferenca"] < 0)
            kpi("📆", "c4", "Faltam (dias)", ritmo["dias_restantes"])
        ui.html(f'<div class="note" style="margin-top:16px">📌 Para bater <b>{formatar_brl(cfg["meta"])}</b> no prazo, '
                f'é faturar <b>{formatar_brl(ritmo["por_mes"])}/mês</b> daqui pra frente. Você consegue! 💪</div>')

    sect(c, "📅", "Faturamento por período")
    with c:
        with ui.element("div").classes("grid w-full").style("grid-template-columns:repeat(5,1fr)"):
            for emoji, chip, nome, lim in [("☀️", "c3", "Hoje", calc.limites_dia(hoje_d)),
                                           ("🗓️", "c1", "Semana", calc.limites_semana(hoje_d)),
                                           ("📆", "c2", "Mês", calc.limites_mes(hoje_d)),
                                           ("📊", "c4", "Trimestre", calc.limites_trimestre(hoje_d)),
                                           ("📈", "c1", "Semestre", calc.limites_semestre(hoje_d))]:
                kpi(emoji, chip, nome, formatar_brl(calc.faturamento_periodo(vendas, *lim)), compact=True)

    sect(c, "📈", "Gráficos")
    with c:
        with ui.element("div").classes("grid w-full").style("grid-template-columns:1fr 1fr"):
            d7 = calc.faturamento_ultimos_dias(vendas, hoje_d, 7)
            with ui.element("div").classes("card").style("padding:18px 18px 6px"):
                ui.html('<div style="font-weight:700;font-size:13.5px;margin-bottom:6px">Últimos 7 dias</div>')
                ui.echart(chart_bars(list(d7["dia"]), [round(x) for x in d7["faturamento"]])).style("height:210px")
            dm = calc.faturamento_por_mes(vendas, 12)
            with ui.element("div").classes("card").style("padding:18px 18px 6px"):
                ui.html('<div style="font-weight:700;font-size:13.5px;margin-bottom:6px">Faturamento por mês</div>')
                ui.echart(chart_bars(list(dm["mes"]), [round(x) for x in dm["faturamento"]])).style("height:210px")
        with ui.element("div").classes("grid w-full").style("grid-template-columns:1fr 1fr;margin-top:16px"):
            dt = calc.faturamento_por_tipo(vendas)
            with ui.element("div").classes("card").style("padding:18px"):
                ui.html('<div style="font-weight:700;font-size:13.5px;margin-bottom:6px">Origem da receita</div>')
                if not dt.empty:
                    nomes = [TIPOS.get(t, t) for t in dt["tipo_plano"]]
                    ui.echart(chart_donut(nomes, [round(x) for x in dt["comissao_total"]])).style("height:200px")
            serie = calc.serie_acumulada_vs_ideal(vendas, cfg["meta"], cfg["inicio"], cfg["data_meta"], 12)
            with ui.element("div").classes("card").style("padding:18px"):
                ui.html('<div style="font-weight:700;font-size:13.5px;margin-bottom:6px">Real x trajetória ideal</div>')
                ui.echart(chart_linha(list(serie["mes"]), [round(x) for x in serie["Real acumulado"]],
                                      [round(x) for x in serie["Trajetória ideal"]])).style("height:200px")


ui.run(title="Painel do Corretor", port=8650, dark=None, reload=False,
       storage_secret="painel-corretor-sense", show=False, favicon="🎯")
