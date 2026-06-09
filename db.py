# -*- coding: utf-8 -*-
"""
db.py — Camada de banco de dados (SQLite).
Cria as tabelas no primeiro uso e oferece funções de CRUD.
O arquivo dados.db é criado automaticamente e PERSISTE entre execuções.
"""
import sqlite3
from pathlib import Path
from datetime import date, datetime
import pandas as pd

from calculos import calcular_comissao

DB_PATH = Path(__file__).parent / "dados.db"


def conectar():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


# ---------------------------------------------------------------------------
# CRIAÇÃO DAS TABELAS
# ---------------------------------------------------------------------------
def init_db(com_exemplos: bool = True):
    """Cria as tabelas se não existirem e popula a config padrão."""
    con = conectar()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT,
            prioridade TEXT DEFAULT 'B',
            ordem_prioridade INTEGER,
            eh_sapo INTEGER DEFAULT 0,
            status TEXT DEFAULT 'a_fazer',
            data_prazo TEXT,
            categoria TEXT,
            criada_em TEXT,
            concluida_em TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            tipo_plano TEXT,
            operadora TEXT,
            vidas INTEGER DEFAULT 1,
            valor_mensal_plano REAL DEFAULT 0,
            data_venda TEXT,
            comissao_total REAL DEFAULT 0,
            observacoes TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS config (
            chave TEXT PRIMARY KEY,
            valor TEXT
        )
    """)

    # Config padrão (só insere se ainda não existir)
    padrao = {
        "meta_total": "100000",
        "data_meta": "2027-01-19",
        "data_inicio": date.today().isoformat(),
        "meta_mensal": "15000",
        "meta_minima": "90000",
        "meta_super": "120000",
    }
    for chave, valor in padrao.items():
        cur.execute("INSERT OR IGNORE INTO config (chave, valor) VALUES (?, ?)", (chave, valor))

    con.commit()

    # Dados de exemplo apenas na primeira vez (tabelas vazias)
    if com_exemplos:
        cur.execute("SELECT COUNT(*) FROM tarefas")
        if cur.fetchone()[0] == 0:
            _seed_exemplos(con)

    con.close()


def _seed_exemplos(con):
    """Insere algumas tarefas e vendas de exemplo para o painel não nascer vazio."""
    hoje = date.today()
    cur = con.cursor()
    agora = datetime.now().isoformat(timespec="seconds")

    tarefas = [
        ("Ligar para 5 leads frios da semana", "Retomar contato e remarcar", "A", 1, 1, "a_fazer", hoje.isoformat(), "Follow-up"),
        ("Fechar proposta PME - Construtora Andrade", "8 vidas, aguardando assinatura", "A", 2, 0, "em_andamento", hoje.isoformat(), "B2B/Empresas"),
        ("Enviar tabela Blue Med p/ casal Souza", "Plano PF enfermaria", "B", 3, 0, "a_fazer", hoje.isoformat(), "B2C"),
        ("Gravar 3 reels sobre planos de adesão", "Roteiro pronto", "B", 4, 0, "agendado", hoje.isoformat(), "Criativos"),
        ("Atualizar planilha de comissões", "Conferir repasses das operadoras", "C", 5, 0, "a_fazer", hoje.isoformat(), "Operacional"),
        ("Responder dúvidas do time no grupo", "", "D", 6, 0, "feito", hoje.isoformat(), "Apoio time"),
    ]
    for t in tarefas:
        concluida = agora if t[5] == "feito" else None
        cur.execute("""INSERT INTO tarefas
            (titulo, descricao, prioridade, ordem_prioridade, eh_sapo, status, data_prazo, categoria, criada_em, concluida_em)
            VALUES (?,?,?,?,?,?,?,?,?,?)""", (*t, agora, concluida))

    from datetime import timedelta
    vendas = [
        ("Maria e João Souza", "PF", "Blue Med", 2, 680, hoje - timedelta(days=2), "Casal, enfermaria"),
        ("Construtora Andrade", "PME", "Ana Costa", 8, 4200, hoje - timedelta(days=5), "Empresa 8 vidas"),
        ("Carlos Mendes", "Adesao", "Trasmontano", 1, 320, hoje - timedelta(days=10), "Via sindicato"),
        ("Família Oliveira", "PF", "Allcare", 4, 1250, hoje - timedelta(days=22), "Plano familiar"),
        ("Padaria Pão Quente", "PME", "Santa Saúde", 5, 2600, hoje - timedelta(days=40), "Fechado mês passado"),
        ("Ana Paula Lima", "Adesao", "Blue Med", 1, 410, hoje - timedelta(days=50), "Fechado mês passado"),
    ]
    for cliente, tipo, oper, vidas, valor, dvenda, obs in vendas:
        comissao = calcular_comissao(tipo, vidas, valor)
        cur.execute("""INSERT INTO vendas
            (cliente, tipo_plano, operadora, vidas, valor_mensal_plano, data_venda, comissao_total, observacoes)
            VALUES (?,?,?,?,?,?,?,?)""",
            (cliente, tipo, oper, vidas, valor, data_iso(dvenda), comissao, obs))
    con.commit()


def data_iso(d):
    return d.isoformat() if hasattr(d, "isoformat") else str(d)


# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
def get_config(chave, padrao=None):
    con = conectar()
    row = con.execute("SELECT valor FROM config WHERE chave = ?", (chave,)).fetchone()
    con.close()
    return row["valor"] if row else padrao


def set_config(chave, valor):
    con = conectar()
    con.execute("INSERT INTO config (chave, valor) VALUES (?, ?) "
                "ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor", (chave, str(valor)))
    con.commit()
    con.close()


def get_config_data(chave):
    """Lê uma config como objeto date."""
    v = get_config(chave)
    try:
        return datetime.fromisoformat(v).date()
    except (TypeError, ValueError):
        return None


def get_config_float(chave, padrao=0.0):
    try:
        return float(get_config(chave))
    except (TypeError, ValueError):
        return padrao


# ---------------------------------------------------------------------------
# TAREFAS
# ---------------------------------------------------------------------------
def listar_tarefas() -> pd.DataFrame:
    con = conectar()
    df = pd.read_sql_query("SELECT * FROM tarefas", con)
    con.close()
    return df


def inserir_tarefa(titulo, prioridade, categoria, data_prazo=None, descricao="",
                   eh_sapo=False, status="a_fazer", ordem_prioridade=None):
    con = conectar()
    if eh_sapo:
        con.execute("UPDATE tarefas SET eh_sapo = 0")  # garante só um sapo
    con.execute("""INSERT INTO tarefas
        (titulo, descricao, prioridade, ordem_prioridade, eh_sapo, status, data_prazo, categoria, criada_em, concluida_em)
        VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (titulo, descricao, prioridade, ordem_prioridade, 1 if eh_sapo else 0,
         status, data_prazo.isoformat() if data_prazo else None, categoria,
         datetime.now().isoformat(timespec="seconds"), None))
    con.commit()
    con.close()


def atualizar_status_tarefa(id_tarefa, status):
    con = conectar()
    concluida = datetime.now().isoformat(timespec="seconds") if status == "feito" else None
    con.execute("UPDATE tarefas SET status = ?, concluida_em = ? WHERE id = ?",
                (status, concluida, id_tarefa))
    con.commit()
    con.close()


def atualizar_tarefa(id_tarefa, campos: dict):
    if not campos:
        return
    con = conectar()
    sets = ", ".join(f"{k} = ?" for k in campos)
    con.execute(f"UPDATE tarefas SET {sets} WHERE id = ?", (*campos.values(), id_tarefa))
    con.commit()
    con.close()


def definir_sapo(id_tarefa):
    con = conectar()
    con.execute("UPDATE tarefas SET eh_sapo = 0")
    con.execute("UPDATE tarefas SET eh_sapo = 1 WHERE id = ?", (id_tarefa,))
    con.commit()
    con.close()


def excluir_tarefa(id_tarefa):
    con = conectar()
    con.execute("DELETE FROM tarefas WHERE id = ?", (id_tarefa,))
    con.commit()
    con.close()


# ---------------------------------------------------------------------------
# VENDAS
# ---------------------------------------------------------------------------
def listar_vendas() -> pd.DataFrame:
    con = conectar()
    df = pd.read_sql_query("SELECT * FROM vendas ORDER BY data_venda DESC", con)
    con.close()
    return df


def inserir_venda(cliente, tipo_plano, operadora, vidas, valor_mensal_plano,
                  data_venda, observacoes=""):
    comissao = calcular_comissao(tipo_plano, vidas, valor_mensal_plano)
    con = conectar()
    con.execute("""INSERT INTO vendas
        (cliente, tipo_plano, operadora, vidas, valor_mensal_plano, data_venda, comissao_total, observacoes)
        VALUES (?,?,?,?,?,?,?,?)""",
        (cliente, tipo_plano, operadora, int(vidas), float(valor_mensal_plano),
         data_venda.isoformat() if hasattr(data_venda, "isoformat") else str(data_venda),
         comissao, observacoes))
    con.commit()
    con.close()
    return comissao


def excluir_venda(id_venda):
    con = conectar()
    con.execute("DELETE FROM vendas WHERE id = ?", (id_venda,))
    con.commit()
    con.close()


def atualizar_venda(id_venda, cliente, tipo_plano, operadora, vidas, valor_mensal_plano,
                    data_venda, observacoes=""):
    comissao = calcular_comissao(tipo_plano, vidas, valor_mensal_plano)
    con = conectar()
    con.execute("""UPDATE vendas SET cliente=?, tipo_plano=?, operadora=?, vidas=?,
        valor_mensal_plano=?, data_venda=?, comissao_total=?, observacoes=? WHERE id=?""",
        (cliente, tipo_plano, operadora, int(vidas), float(valor_mensal_plano),
         data_venda.isoformat() if hasattr(data_venda, "isoformat") else str(data_venda),
         comissao, observacoes, id_venda))
    con.commit()
    con.close()
    return comissao
