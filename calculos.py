# -*- coding: utf-8 -*-
"""
calculos.py — Motor de comissão e agregações por período.
Todo o cérebro de cálculo do painel mora aqui (fácil de evoluir depois).
"""
from datetime import date, datetime, timedelta
import pandas as pd

# ---------------------------------------------------------------------------
# MOTOR DE COMISSÃO
# ---------------------------------------------------------------------------
# Premiação por vida, conforme o tipo de plano.
PREMIO_POR_VIDA = {
    "Adesao": 500,   # Adesão: R$ 500 por vida
    "PF": 450,       # Pessoa física: R$ 450 por vida
    "PME": 100,      # Empresa: R$ 100 por vida
}


def calcular_comissao(tipo_plano: str, vidas: int, valor_mensal_plano: float) -> float:
    """Comissão = 100% do valor mensal + (vidas * prêmio por vida do tipo)."""
    premio = PREMIO_POR_VIDA.get(tipo_plano, 0)
    return float(valor_mensal_plano) + int(vidas) * premio


# ---------------------------------------------------------------------------
# FORMATAÇÃO BRASILEIRA
# ---------------------------------------------------------------------------
def formatar_brl(valor: float) -> str:
    """Formata um número como R$ 1.234,56 (padrão brasileiro)."""
    try:
        v = float(valor)
    except (TypeError, ValueError):
        v = 0.0
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_data(d) -> str:
    """Formata uma data como dd/mm/aaaa."""
    if d is None or (isinstance(d, float) and pd.isna(d)):
        return ""
    if isinstance(d, str):
        try:
            d = datetime.fromisoformat(d).date()
        except ValueError:
            return d
    if isinstance(d, datetime):
        d = d.date()
    return d.strftime("%d/%m/%Y")


# ---------------------------------------------------------------------------
# AGREGAÇÕES DE FATURAMENTO (recebem o DataFrame de vendas)
# ---------------------------------------------------------------------------
def _prep_vendas(df: pd.DataFrame) -> pd.DataFrame:
    """Garante colunas e tipos corretos para os cálculos."""
    if df is None or df.empty:
        return pd.DataFrame(columns=["data_venda", "comissao_total", "tipo_plano"])
    df = df.copy()
    df["data_venda"] = pd.to_datetime(df["data_venda"], errors="coerce")
    df["comissao_total"] = pd.to_numeric(df["comissao_total"], errors="coerce").fillna(0)
    return df


def faturamento_total(df: pd.DataFrame) -> float:
    df = _prep_vendas(df)
    return float(df["comissao_total"].sum())


def faturamento_periodo(df: pd.DataFrame, inicio: date, fim: date) -> float:
    """Soma das comissões entre duas datas (inclusive)."""
    df = _prep_vendas(df)
    if df.empty:
        return 0.0
    mask = (df["data_venda"].dt.date >= inicio) & (df["data_venda"].dt.date <= fim)
    return float(df.loc[mask, "comissao_total"].sum())


def limites_dia(hoje: date):
    return hoje, hoje


def limites_semana(hoje: date):
    """Segunda a domingo da semana corrente."""
    inicio = hoje - timedelta(days=hoje.weekday())  # segunda
    fim = inicio + timedelta(days=6)                # domingo
    return inicio, fim


def limites_mes(hoje: date):
    inicio = hoje.replace(day=1)
    if hoje.month == 12:
        fim = date(hoje.year, 12, 31)
    else:
        fim = date(hoje.year, hoje.month + 1, 1) - timedelta(days=1)
    return inicio, fim


def limites_trimestre(hoje: date):
    tri = (hoje.month - 1) // 3            # 0,1,2,3
    mes_ini = tri * 3 + 1
    inicio = date(hoje.year, mes_ini, 1)
    mes_fim = mes_ini + 2
    if mes_fim == 12:
        fim = date(hoje.year, 12, 31)
    else:
        fim = date(hoje.year, mes_fim + 1, 1) - timedelta(days=1)
    return inicio, fim


def limites_semestre(hoje: date):
    if hoje.month <= 6:
        return date(hoje.year, 1, 1), date(hoje.year, 6, 30)
    return date(hoje.year, 7, 1), date(hoje.year, 12, 31)


def faturamento_por_tipo(df: pd.DataFrame) -> pd.DataFrame:
    """Faturamento agrupado por tipo de plano (PF, Adesao, PME)."""
    df = _prep_vendas(df)
    if df.empty:
        return pd.DataFrame({"tipo_plano": [], "comissao_total": []})
    return df.groupby("tipo_plano", as_index=False)["comissao_total"].sum()


def faturamento_ultimos_dias(df: pd.DataFrame, hoje: date, n: int = 7) -> pd.DataFrame:
    df = _prep_vendas(df)
    linhas = []
    for i in range(n - 1, -1, -1):
        d = hoje - timedelta(days=i)
        total = faturamento_periodo(df, d, d)
        linhas.append({"dia": d.strftime("%d/%m"), "faturamento": total})
    return pd.DataFrame(linhas)


def faturamento_por_mes(df: pd.DataFrame, meses: int = 12) -> pd.DataFrame:
    df = _prep_vendas(df)
    hoje = date.today()
    linhas = []
    ano, mes = hoje.year, hoje.month
    # gera lista dos últimos N meses
    seq = []
    for _ in range(meses):
        seq.append((ano, mes))
        mes -= 1
        if mes == 0:
            mes = 12
            ano -= 1
    for ano_i, mes_i in reversed(seq):
        ini = date(ano_i, mes_i, 1)
        _, fim = limites_mes(ini)
        total = faturamento_periodo(df, ini, fim)
        linhas.append({"mes": ini.strftime("%b/%y"), "faturamento": total})
    return pd.DataFrame(linhas)


def serie_acumulada_vs_ideal(df: pd.DataFrame, meta_total, data_inicio, data_meta, meses=12) -> pd.DataFrame:
    """Acumulado real x trajetória ideal, mês a mês (para o gráfico de linha)."""
    df = _prep_vendas(df)
    hoje = date.today()
    total_dias = max(1, (data_meta - data_inicio).days)
    linhas = []
    ano, mes = hoje.year, hoje.month
    seq = []
    for _ in range(meses):
        seq.append((ano, mes))
        mes -= 1
        if mes == 0:
            mes = 12
            ano -= 1
    for ano_i, mes_i in reversed(seq):
        _, fim_mes = limites_mes(date(ano_i, mes_i, 1))
        real = faturamento_periodo(df, date(2000, 1, 1), fim_mes)  # acumulado até o fim do mês
        dias = (fim_mes - data_inicio).days
        ideal = max(0.0, min(meta_total, meta_total * dias / total_dias))
        linhas.append({
            "mes": fim_mes.strftime("%b/%y"),
            "Real acumulado": real,
            "Trajetória ideal": ideal,
        })
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------------------
# RITMO / META
# ---------------------------------------------------------------------------
def calcular_ritmo(acumulado, meta_total, data_inicio, data_meta, hoje=None):
    """Retorna dicionário com ideal de hoje, diferença, situação e cor."""
    if hoje is None:
        hoje = date.today()
    total_dias = max(1, (data_meta - data_inicio).days)
    dias_decorridos = max(0, (hoje - data_inicio).days)
    ideal = max(0.0, min(meta_total, meta_total * dias_decorridos / total_dias))
    diferenca = acumulado - ideal

    if diferenca >= 0:
        situacao, cor = "🟢 No ritmo / adiantado", "#1e8e3e"
    elif diferenca >= -5000:
        situacao, cor = "🟡 Ligeiramente atrasado", "#f9ab00"
    else:
        situacao, cor = "🔴 Atrasado", "#d93025"

    dias_restantes = max(1, (data_meta - hoje).days)
    meses_restantes = max(1.0, dias_restantes / 30.44)
    falta = max(0.0, meta_total - acumulado)
    por_mes = falta / meses_restantes

    return {
        "ideal": ideal,
        "diferenca": diferenca,
        "situacao": situacao,
        "cor": cor,
        "falta": falta,
        "por_mes": por_mes,
        "dias_restantes": dias_restantes,
    }
