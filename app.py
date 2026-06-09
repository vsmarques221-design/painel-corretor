# -*- coding: utf-8 -*-
"""
app.py — Painel do Corretor (Streamlit)
Tarefas (método ABCDE + Sapo do Dia) e Vendas/Meta com velocímetro.
Rode com:  streamlit run app.py
"""
from datetime import date, datetime
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

import db
import calculos as calc
from calculos import formatar_brl, formatar_data

# ===========================================================================
# CONFIG DA PÁGINA + ESTILO
# ===========================================================================
st.set_page_config(page_title="Painel do Corretor", page_icon="🐸", layout="wide")

db.init_db()  # cria o banco e dados de exemplo na primeira vez

st.markdown("""
<style>
    .bloco {background:#ffffff;border-radius:16px;padding:18px 22px;margin-bottom:14px;
            box-shadow:0 2px 10px rgba(0,0,0,.06);border:1px solid #eef0f2;}
    .sapo-card {background:linear-gradient(135deg,#0b3d2e 0%,#1e8e3e 100%);color:#fff;
                border-radius:18px;padding:22px 26px;margin-bottom:8px;}
    .sapo-card h2 {margin:0;font-size:1.0rem;letter-spacing:1px;opacity:.85;}
    .sapo-card h1 {margin:6px 0 0 0;font-size:1.8rem;}
    .fala-sapo {font-size:1.05rem;font-style:italic;opacity:.95;margin-top:8px;}
    .kpi {text-align:center;}
    .kpi .num {font-size:2.0rem;font-weight:800;}
    .kpi .lbl {font-size:.85rem;color:#5f6368;text-transform:uppercase;letter-spacing:.5px;}
    .badge {display:inline-block;padding:2px 10px;border-radius:20px;font-weight:700;
            font-size:.8rem;color:#fff;margin-right:6px;}
    .col-kanban {background:#f7f9fa;border-radius:14px;padding:12px;min-height:120px;}
    .col-kanban h4 {margin:.2rem 0 .6rem 0;}
    .tarefa-item {background:#fff;border-radius:10px;padding:8px 10px;margin-bottom:8px;
                  border-left:5px solid #ccc;box-shadow:0 1px 4px rgba(0,0,0,.05);font-size:.9rem;}
    h1,h2,h3 {color:#0b3d2e;}
</style>
""", unsafe_allow_html=True)

CORES_PRIORIDADE = {"A": "#d93025", "B": "#e8710a", "C": "#f9ab00", "D": "#1a73e8", "E": "#5f6368"}
STATUS_LABEL = {"a_fazer": "📋 A fazer", "em_andamento": "⚙️ Em andamento",
                "agendado": "📅 Agendado", "feito": "✅ Feito"}
STATUS_COR = {"a_fazer": "#5f6368", "em_andamento": "#1a73e8", "agendado": "#f9ab00", "feito": "#1e8e3e"}
CATEGORIAS = ["B2C", "B2B/Empresas", "Criativos", "Follow-up", "Operacional", "Apoio time"]
OPERADORAS = ["Blue Med", "Allcare", "Trasmontano", "Ana Costa", "Santa Saúde", "Outra"]
TIPOS = {"PF": "PF (pessoa física)", "Adesao": "Adesão", "PME": "PME (empresa)"}


def fala_do_sapo(pct):
    """Frase motivacional/cômica do sapo conforme o % da meta de 100k."""
    if pct <= 0:
        return "Cadê as vendas, corretor?! 🐸 Esse sapo aqui tá com fome de comissão!"
    if pct < 0.25:
        return "Tá começando... mas bora acelerar! O sapo não come mosca parada. 🪰"
    if pct < 0.50:
        return "Pegando ritmo! Engole mais um sapo difícil e fecha outra venda. 💪"
    if pct < 0.75:
        return "Mais da metade! O sapo tá orgulhoso de você. 🐸✨"
    if pct < 1.0:
        return "Quase lá! Falta um pulinho pra estourar a meta! 🚀"
    if pct < 1.2:
        return "META BATIDA! 🎉🐸 Agora é a supermeta, fenômeno!"
    return "SUPERMETA! Você é uma MÁQUINA de vender! 🏆🚀"


# ===========================================================================
# DADOS GLOBAIS
# ===========================================================================
def carregar():
    return db.listar_tarefas(), db.listar_vendas()


tarefas_df, vendas_df = carregar()

META_TOTAL = db.get_config_float("meta_total", 100000)
META_MENSAL = db.get_config_float("meta_mensal", 15000)
META_MINIMA = db.get_config_float("meta_minima", 90000)
META_SUPER = db.get_config_float("meta_super", 120000)
DATA_META = db.get_config_data("data_meta") or date(2027, 1, 19)
DATA_INICIO = db.get_config_data("data_inicio") or date.today()

ACUMULADO = calc.faturamento_total(vendas_df)
HOJE = date.today()

# ===========================================================================
# MENU LATERAL
# ===========================================================================
st.sidebar.markdown("## 🐸 Painel do Corretor")
pagina = st.sidebar.radio("Navegar", ["🌅 Hoje", "✅ Tarefas", "💰 Vendas", "🎯 Meta & Faturamento"])

with st.sidebar.expander("⚙️ Configurações (avançado)"):
    st.caption("Você quase nunca precisa mexer aqui.")
    nova_meta = st.number_input("Meta total (R$)", value=float(META_TOTAL), step=1000.0)
    nova_mensal = st.number_input("Meta mensal (R$)", value=float(META_MENSAL), step=500.0)
    nova_min = st.number_input("Meta mínima (R$)", value=float(META_MINIMA), step=1000.0)
    nova_super = st.number_input("Supermeta (R$)", value=float(META_SUPER), step=1000.0)
    nova_data_meta = st.date_input("Data da meta", value=DATA_META, format="DD/MM/YYYY")
    if st.button("Salvar configurações"):
        db.set_config("meta_total", nova_meta)
        db.set_config("meta_mensal", nova_mensal)
        db.set_config("meta_minima", nova_min)
        db.set_config("meta_super", nova_super)
        db.set_config("data_meta", nova_data_meta.isoformat())
        st.success("Configurações salvas!")
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.metric("Acumulado", formatar_brl(ACUMULADO))
st.sidebar.metric("% da meta (100k)", f"{(ACUMULADO/META_TOTAL*100):.1f}%")


# ===========================================================================
# COMPONENTES VISUAIS
# ===========================================================================
def velocimetro(acumulado):
    """Medidor tipo velocímetro rumo aos 100k, com zonas 90k (mín) e 120k (super)."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=acumulado,
        number={"prefix": "R$ ", "valueformat": ",.0f", "font": {"size": 40}},
        delta={"reference": META_TOTAL, "valueformat": ",.0f",
               "increasing": {"color": "#1e8e3e"}, "decreasing": {"color": "#d93025"}},
        title={"text": "Rumo aos R$ 100.000", "font": {"size": 20}},
        gauge={
            "axis": {"range": [0, META_SUPER], "tickformat": ",.0f"},
            "bar": {"color": "#0b3d2e", "thickness": 0.28},
            "steps": [
                {"range": [0, META_MINIMA], "color": "#fde0dc"},
                {"range": [META_MINIMA, META_TOTAL], "color": "#fef3c7"},
                {"range": [META_TOTAL, META_SUPER], "color": "#d6f0dd"},
            ],
            "threshold": {"line": {"color": "#d93025", "width": 4},
                          "thickness": 0.85, "value": META_TOTAL},
        },
    ))
    fig.update_layout(height=320, margin=dict(l=20, r=20, t=60, b=10),
                      paper_bgcolor="rgba(0,0,0,0)")
    return fig


def barra_meta(acumulado, alvo, rotulo, cor):
    pct = min(acumulado / alvo, 1.0) if alvo else 0
    falta = max(0, alvo - acumulado)
    atingida = acumulado >= alvo
    txt = "✅ Atingida!" if atingida else f"Falta {formatar_brl(falta)}"
    st.markdown(f"**{rotulo}** — {formatar_brl(alvo)}")
    st.progress(pct, text=f"{acumulado/alvo*100:.1f}%  •  {txt}")


# ===========================================================================
# PÁGINA: HOJE
# ===========================================================================
def pagina_hoje():
    st.title("🌅 Hoje")
    st.caption(datetime.now().strftime("%A, %d/%m/%Y").capitalize())

    pct = ACUMULADO / META_TOTAL if META_TOTAL else 0

    # ---- SAPO DO DIA ----
    sapo = tarefas_df[tarefas_df["eh_sapo"] == 1]
    titulo_sapo = sapo.iloc[0]["titulo"] if not sapo.empty else "⚠️ Defina seu sapo do dia na aba Tarefas!"
    st.markdown(f"""
    <div class="sapo-card">
        <h2>🐸 O SAPO DO DIA — sua tarefa mais importante</h2>
        <h1>{titulo_sapo}</h1>
        <div class="fala-sapo">{fala_do_sapo(pct)}</div>
    </div>""", unsafe_allow_html=True)

    # ---- KPIs ----
    abertas = int((tarefas_df["status"] != "feito").sum()) if not tarefas_df.empty else 0
    feitas_hoje = 0
    if not tarefas_df.empty:
        conc = pd.to_datetime(tarefas_df["concluida_em"], errors="coerce")
        feitas_hoje = int(((tarefas_df["status"] == "feito") & (conc.dt.date == HOJE)).sum())
    fat_hoje = calc.faturamento_periodo(vendas_df, HOJE, HOJE)

    c1, c2, c3, c4 = st.columns(4)
    for col, lbl, num, cor in [
        (c1, "Tarefas abertas", abertas, "#1a73e8"),
        (c2, "Feitas hoje", feitas_hoje, "#1e8e3e"),
        (c3, "Faturamento hoje", formatar_brl(fat_hoje), "#1e8e3e"),
        (c4, "% da meta 100k", f"{pct*100:.1f}%", "#0b3d2e"),
    ]:
        col.markdown(f'<div class="bloco kpi"><div class="lbl">{lbl}</div>'
                     f'<div class="num" style="color:{cor}">{num}</div></div>', unsafe_allow_html=True)

    # ---- PROGRESSO DAS TAREFAS ----
    st.markdown("### 📊 Progresso das tarefas")
    if not tarefas_df.empty:
        total = len(tarefas_df)
        feitas = int((tarefas_df["status"] == "feito").sum())
        st.progress(feitas / total, text=f"{feitas} de {total} tarefas concluídas ({feitas/total*100:.0f}%)")
        cont = tarefas_df["status"].value_counts().to_dict()
        cols = st.columns(4)
        for col, stt in zip(cols, ["a_fazer", "em_andamento", "agendado", "feito"]):
            col.markdown(f'<div class="bloco kpi"><div class="lbl">{STATUS_LABEL[stt]}</div>'
                         f'<div class="num" style="color:{STATUS_COR[stt]}">{cont.get(stt,0)}</div></div>',
                         unsafe_allow_html=True)
    else:
        st.info("Sem tarefas ainda. Cadastre na aba Tarefas.")

    # ---- KANBAN ----
    st.markdown("### 🗂️ Quadro de tarefas")
    cols = st.columns(4)
    for col, stt in zip(cols, ["a_fazer", "em_andamento", "agendado", "feito"]):
        with col:
            st.markdown(f"#### {STATUS_LABEL[stt]}")
            sub = tarefas_df[tarefas_df["status"] == stt] if not tarefas_df.empty else pd.DataFrame()
            if sub.empty:
                st.caption("—")
            for _, t in sub.sort_values("prioridade").iterrows():
                cor = CORES_PRIORIDADE.get(t["prioridade"], "#ccc")
                sapo_ico = "🐸 " if t["eh_sapo"] == 1 else ""
                st.markdown(
                    f'<div class="tarefa-item" style="border-left-color:{cor}">'
                    f'<span class="badge" style="background:{cor}">{t["prioridade"]}</span>'
                    f'{sapo_ico}{t["titulo"]}</div>', unsafe_allow_html=True)


# ===========================================================================
# PÁGINA: TAREFAS
# ===========================================================================
def pagina_tarefas():
    st.title("✅ Tarefas")

    with st.expander("➕ Nova tarefa", expanded=tarefas_df.empty):
        with st.form("nova_tarefa", clear_on_submit=True):
            c1, c2, c3 = st.columns([3, 1, 1])
            titulo = c1.text_input("Título *")
            prioridade = c2.selectbox("Prioridade", ["A", "B", "C", "D", "E"])
            categoria = c3.selectbox("Categoria", CATEGORIAS)
            c4, c5, c6 = st.columns([1, 1, 1])
            prazo = c4.date_input("Prazo", value=HOJE, format="DD/MM/YYYY")
            status = c5.selectbox("Status", list(STATUS_LABEL.keys()),
                                  format_func=lambda s: STATUS_LABEL[s])
            eh_sapo = c6.checkbox("🐸 É o sapo do dia?")
            descricao = st.text_area("Descrição (opcional)", height=68)
            if st.form_submit_button("Salvar tarefa", type="primary"):
                if not titulo.strip():
                    st.error("O título é obrigatório.")
                else:
                    db.inserir_tarefa(titulo.strip(), prioridade, categoria, prazo,
                                      descricao, eh_sapo, status)
                    st.success("Tarefa adicionada!")
                    st.rerun()

    if tarefas_df.empty:
        st.info("Nenhuma tarefa cadastrada ainda.")
        return

    # Filtros
    c1, c2, c3 = st.columns(3)
    f_status = c1.multiselect("Status", list(STATUS_LABEL.keys()),
                              format_func=lambda s: STATUS_LABEL[s])
    f_prior = c2.multiselect("Prioridade", ["A", "B", "C", "D", "E"])
    f_cat = c3.multiselect("Categoria", CATEGORIAS)

    df = tarefas_df.copy()
    if f_status:
        df = df[df["status"].isin(f_status)]
    if f_prior:
        df = df[df["prioridade"].isin(f_prior)]
    if f_cat:
        df = df[df["categoria"].isin(f_cat)]

    st.markdown("### Gerenciar tarefas")
    for _, t in df.sort_values(["prioridade", "ordem_prioridade"]).iterrows():
        cor = CORES_PRIORIDADE.get(t["prioridade"], "#ccc")
        with st.container():
            cols = st.columns([0.5, 4, 2, 1.5, 1, 1])
            cols[0].markdown(f'<span class="badge" style="background:{cor}">{t["prioridade"]}</span>',
                             unsafe_allow_html=True)
            sapo_ico = "🐸 " if t["eh_sapo"] == 1 else ""
            cols[1].markdown(f"{sapo_ico}**{t['titulo']}**  \n<small style='color:#888'>{t['categoria'] or ''}</small>",
                             unsafe_allow_html=True)
            novo_status = cols[2].selectbox("Status", list(STATUS_LABEL.keys()),
                                            index=list(STATUS_LABEL.keys()).index(t["status"]),
                                            format_func=lambda s: STATUS_LABEL[s],
                                            key=f"st_{t['id']}", label_visibility="collapsed")
            if novo_status != t["status"]:
                db.atualizar_status_tarefa(t["id"], novo_status)
                st.rerun()
            if cols[3].button("🐸 Sapo", key=f"sapo_{t['id']}"):
                db.definir_sapo(t["id"])
                st.rerun()
            prazo_fmt = formatar_data(t["data_prazo"])
            cols[4].caption(prazo_fmt)
            if cols[5].button("🗑️", key=f"del_{t['id']}"):
                db.excluir_tarefa(t["id"])
                st.rerun()

    # Visão por categoria
    st.markdown("### 📂 Tarefas abertas por categoria")
    abertas = tarefas_df[tarefas_df["status"] != "feito"]
    if not abertas.empty:
        cont = abertas["categoria"].value_counts().reset_index()
        cont.columns = ["Categoria", "Abertas"]
        st.dataframe(cont, hide_index=True, use_container_width=True)


# ===========================================================================
# PÁGINA: VENDAS
# ===========================================================================
def pagina_vendas():
    st.title("💰 Vendas")

    with st.expander("➕ Nova venda", expanded=vendas_df.empty):
        with st.form("nova_venda", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            cliente = c1.text_input("Cliente *")
            tipo = c2.selectbox("Tipo do plano", list(TIPOS.keys()), format_func=lambda t: TIPOS[t])
            operadora = c3.selectbox("Operadora", OPERADORAS)
            c4, c5, c6 = st.columns(3)
            vidas = c4.number_input("Nº de vidas", min_value=0, value=1, step=1)
            valor = c5.number_input("Valor mensal do plano (R$)", min_value=0.0, value=0.0, step=50.0)
            data_venda = c6.date_input("Data da venda", value=HOJE, format="DD/MM/YYYY")
            obs = st.text_input("Observações (opcional)")

            # Prévia da comissão em tempo real
            previa = calc.calcular_comissao(tipo, vidas, valor)
            st.info(f"💡 Comissão que será gerada: **{formatar_brl(previa)}**  "
                    f"({formatar_brl(valor)} + {int(vidas)} vidas × {formatar_brl(calc.PREMIO_POR_VIDA[tipo])})")

            if st.form_submit_button("Salvar venda", type="primary"):
                if not cliente.strip():
                    st.error("O nome do cliente é obrigatório.")
                else:
                    com = db.inserir_venda(cliente.strip(), tipo, operadora, vidas, valor, data_venda, obs)
                    st.success(f"Venda registrada! Comissão gerada: {formatar_brl(com)}")
                    st.balloons()
                    st.rerun()

    if vendas_df.empty:
        st.info("Nenhuma venda registrada ainda.")
        return

    st.metric("Faturamento total (comissões)", formatar_brl(calc.faturamento_total(vendas_df)))

    # Tabela
    show = vendas_df.copy()
    show["data_venda"] = show["data_venda"].apply(formatar_data)
    show["valor_mensal_plano"] = show["valor_mensal_plano"].apply(formatar_brl)
    show["comissao_total"] = show["comissao_total"].apply(formatar_brl)
    show = show.rename(columns={
        "cliente": "Cliente", "tipo_plano": "Tipo", "operadora": "Operadora",
        "vidas": "Vidas", "valor_mensal_plano": "Valor mensal", "data_venda": "Data",
        "comissao_total": "Comissão", "observacoes": "Obs."})
    st.dataframe(show[["id", "Cliente", "Tipo", "Operadora", "Vidas",
                       "Valor mensal", "Data", "Comissão", "Obs."]],
                 hide_index=True, use_container_width=True)

    # Excluir
    with st.expander("🗑️ Excluir uma venda"):
        ids = vendas_df["id"].tolist()
        sel = st.selectbox("Escolha o ID da venda", ids,
                           format_func=lambda i: f"#{i} - {vendas_df[vendas_df['id']==i].iloc[0]['cliente']}")
        if st.button("Excluir venda selecionada"):
            db.excluir_venda(sel)
            st.rerun()


# ===========================================================================
# PÁGINA: META & FATURAMENTO
# ===========================================================================
def pagina_meta():
    st.title("🎯 Meta & Faturamento")
    st.caption(f"Rumo a {formatar_brl(META_TOTAL)} até {formatar_data(DATA_META)} "
               f"— mínima {formatar_brl(META_MINIMA)} • supermeta {formatar_brl(META_SUPER)}")

    ritmo = calc.calcular_ritmo(ACUMULADO, META_TOTAL, DATA_INICIO, DATA_META, HOJE)

    # ---- VELOCÍMETRO + cartões ----
    c1, c2 = st.columns([1.4, 1])
    with c1:
        st.plotly_chart(velocimetro(ACUMULADO), use_container_width=True)
    with c2:
        st.markdown("#### 🪜 Suas três metas")
        barra_meta(ACUMULADO, META_MINIMA, "🟡 Mínima", "#f9ab00")
        barra_meta(ACUMULADO, META_TOTAL, "🎯 Meta", "#1a73e8")
        barra_meta(ACUMULADO, META_SUPER, "🚀 Supermeta", "#1e8e3e")

    # ---- RITMO ----
    st.markdown("### ⏱️ Ritmo")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Acumulado", formatar_brl(ACUMULADO))
    c2.metric("Ideal hoje", formatar_brl(ritmo["ideal"]))
    c3.metric("Diferença", formatar_brl(ritmo["diferenca"]),
              delta=f"{'acima' if ritmo['diferenca']>=0 else 'abaixo'} do ideal")
    c4.markdown(f'<div class="bloco kpi"><div class="lbl">Situação</div>'
                f'<div class="num" style="font-size:1.1rem;color:{ritmo["cor"]}">{ritmo["situacao"]}</div></div>',
                unsafe_allow_html=True)
    st.info(f"📌 Para bater os {formatar_brl(META_TOTAL)} no prazo, você precisa faturar "
            f"**{formatar_brl(ritmo['por_mes'])}/mês** daqui pra frente "
            f"({ritmo['dias_restantes']} dias restantes).")

    # ---- PERÍODOS ----
    st.markdown("### 📊 Faturamento por período")
    periodos = [
        ("Hoje", calc.limites_dia(HOJE)),
        ("Semana", calc.limites_semana(HOJE)),
        ("Mês", calc.limites_mes(HOJE)),
        ("Trimestre", calc.limites_trimestre(HOJE)),
        ("Semestre", calc.limites_semestre(HOJE)),
    ]
    cols = st.columns(5)
    for col, (nome, (ini, fim)) in zip(cols, periodos):
        total = calc.faturamento_periodo(vendas_df, ini, fim)
        col.metric(nome, formatar_brl(total))

    # ---- META MENSAL ----
    ini_mes, fim_mes = calc.limites_mes(HOJE)
    fat_mes = calc.faturamento_periodo(vendas_df, ini_mes, fim_mes)
    st.markdown(f"#### 📅 Mês atual vs meta mensal ({formatar_brl(META_MENSAL)})")
    st.progress(min(fat_mes / META_MENSAL, 1.0) if META_MENSAL else 0,
                text=f"{formatar_brl(fat_mes)} de {formatar_brl(META_MENSAL)} "
                     f"({fat_mes/META_MENSAL*100:.0f}%)")

    # ---- GRÁFICOS ----
    st.markdown("### 📈 Gráficos")
    g1, g2 = st.columns(2)
    with g1:
        d7 = calc.faturamento_ultimos_dias(vendas_df, HOJE, 7)
        fig = px.bar(d7, x="dia", y="faturamento", title="Últimos 7 dias",
                     color_discrete_sequence=["#1a73e8"])
        fig.update_layout(height=300, yaxis_title="R$", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    with g2:
        dm = calc.faturamento_por_mes(vendas_df, 12)
        fig = px.bar(dm, x="mes", y="faturamento", title="Faturamento por mês",
                     color_discrete_sequence=["#1e8e3e"])
        fig.update_layout(height=300, yaxis_title="R$", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    g3, g4 = st.columns(2)
    with g3:
        dt = calc.faturamento_por_tipo(vendas_df)
        if not dt.empty:
            dt["tipo_plano"] = dt["tipo_plano"].map(lambda t: TIPOS.get(t, t))
            fig = px.pie(dt, names="tipo_plano", values="comissao_total", hole=0.45,
                         title="Origem da receita (PF / Adesão / PME)",
                         color_discrete_sequence=px.colors.sequential.Greens_r)
            fig.update_layout(height=320)
            st.plotly_chart(fig, use_container_width=True)
    with g4:
        serie = calc.serie_acumulada_vs_ideal(vendas_df, META_TOTAL, DATA_INICIO, DATA_META, 12)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=serie["mes"], y=serie["Real acumulado"],
                                 name="Real acumulado", line=dict(color="#1e8e3e", width=3)))
        fig.add_trace(go.Scatter(x=serie["mes"], y=serie["Trajetória ideal"],
                                 name="Trajetória ideal", line=dict(color="#5f6368", width=2, dash="dash")))
        fig.update_layout(title="Acumulado real x trajetória ideal", height=320,
                          yaxis_title="R$", legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig, use_container_width=True)


# ===========================================================================
# ROTEAMENTO
# ===========================================================================
if pagina.startswith("🌅"):
    pagina_hoje()
elif pagina.startswith("✅"):
    pagina_tarefas()
elif pagina.startswith("💰"):
    pagina_vendas()
else:
    pagina_meta()
