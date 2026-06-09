# 🐸 Painel do Corretor

Painel de produtividade e faturamento para corretor de planos de saúde.
Gestão de tarefas (método ABCDE + Sapo do Dia) e acompanhamento da meta de
**R$ 100.000 acumulados até 19/01/2027**, com velocímetro, mínima (R$ 90k),
supermeta (R$ 120k) e meta mensal (R$ 15k).

Feito em **Python + Streamlit + SQLite + Pandas + Plotly**. Roda 100% offline
no seu computador. Seus dados ficam salvos em `dados.db` e **não somem** ao fechar.

---

## ✅ Como rodar (jeito fácil — Windows)

1. Instale o Python (uma vez só): https://www.python.org/downloads/
   - Na tela de instalação, **marque a caixinha "Add Python to PATH"**.
2. Abra a pasta `painel_corretor`.
3. Dê **dois cliques** no arquivo **`iniciar.bat`**.
4. Vai abrir uma janela preta instalando tudo (só na 1ª vez) e, em seguida,
   o painel abre sozinho no seu navegador.
5. Para **fechar** o painel, feche a janela preta.

## 🧑‍💻 Como rodar (pelo terminal)

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## 🗂️ O que tem em cada tela

- **🌅 Hoje** — Sapo do Dia em destaque (com frase motivacional do sapo 🐸),
  KPIs, progresso das tarefas e quadro (kanban) por status.
- **✅ Tarefas** — cadastro, filtros, mudança de status, definir sapo e excluir.
- **💰 Vendas** — registro de venda com prévia da comissão em tempo real e tabela.
- **🎯 Meta & Faturamento** — velocímetro rumo aos 100k, três metas (mín/meta/super)
  em % e R$, indicador de ritmo, faturamento por dia/semana/mês/trimestre/semestre,
  meta mensal e gráficos (7 dias, meses, pizza por tipo, real x ideal).

## 💸 Regra da comissão

```
comissão = valor_mensal_do_plano + (vidas × prêmio_por_vida)
prêmio por vida: Adesão = R$ 500 | PF = R$ 450 | PME = R$ 100
```

## 📁 Arquivos

| Arquivo | Função |
|---|---|
| `app.py` | Interface (Streamlit) |
| `db.py` | Banco de dados (SQLite) |
| `calculos.py` | Motor de comissão e agregações |
| `requirements.txt` | Dependências |
| `iniciar.bat` | Lançador de 2 cliques (Windows) |
| `dados.db` | Seus dados (criado no 1º uso) |

## 🔧 Evoluir depois

O código está separado em camadas (`db` / `calculos` / `app`) justamente para
facilitar adicionar **leads e CRM** no futuro: basta criar uma nova tabela em
`db.py`, as funções de cálculo em `calculos.py` e uma nova página em `app.py`.
