"""
Gera os gráficos do README (pasta imagens/) a partir do banco SQLite.

Como rodar, depois de montar_sqlite.py:
    python scripts/gerar_graficos.py
"""

import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parent.parent
IMAGENS = RAIZ / "imagens"
IMAGENS.mkdir(exist_ok=True)
# Mesmas cores do painel
VERDE, BARRO, IPE, TEXTO, APOIO = "#007A5E", "#D2562B", "#E5A823", "#14231F", "#5C6F69"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

plt.rcParams.update({
    "font.size": 11, "text.color": TEXTO, "axes.labelcolor": APOIO, "xtick.color": APOIO, "ytick.color": APOIO,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#C6D1CC",
    "axes.grid": True, "grid.color": "#DCE4E0", "axes.axisbelow": True,
})
pct = FuncFormatter(lambda x, _: f"{x:.0f}%")


def br(valor, casas=1):
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def salvar(fig, titulo, nome):
    fig.suptitle(titulo, x=0.02, ha="left", fontsize=14, fontweight="bold")
    fig.savefig(IMAGENS / nome, dpi=150)
    plt.close(fig)


with sqlite3.connect(RAIZ / "dados" / "casa_cerrado.db") as con:
    v = pd.read_sql(
        """SELECT v.*, p.categoria, vd.nome_vendedor, l.nome_loja
           FROM vendas v
           JOIN produtos p USING (cod_produto)
           JOIN vendedores vd USING (cod_vendedor)
           JOIN lojas l ON l.cod_loja = v.cod_loja""", con, parse_dates=["data_venda"])
v["tabela"] = v["quantidade"] * v["preco_unitario"]
v["receita"] = v["tabela"] * (1 - v["desconto_pct"])
v["lucro"] = v["receita"] - v["quantidade"] * v["custo_unitario"]
v["ano"], v["mes"] = v["data_venda"].dt.year, v["data_venda"].dt.month
v25 = v[v["ano"] == 2025]


def indicadores(grupo):
    g = grupo[["tabela", "receita", "lucro"]].sum()
    return g.assign(desconto=100 * (1 - g["receita"] / g["tabela"]), margem=100 * g["lucro"] / g["receita"])


# 1. Variação do lucro por categoria
lucro = v.pivot_table(index="categoria", columns="ano", values="lucro", aggfunc="sum")
dif = ((lucro[2025] - lucro[2024]) / 1000).sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
barras = ax.barh(dif.index, dif, color=[BARRO if x < 0 else VERDE for x in dif], height=0.6)
ax.bar_label(barras, [("+" if x > 0 else "−") + br(abs(x), 0) for x in dif], padding=4)
ax.axvline(0, color=APOIO, lw=1)
ax.set_xlim(-470, 90)
ax.grid(axis="y", visible=False)
ax.set_xlabel("Variação do lucro bruto, 2025 sobre 2024 (R$ mil)")
salvar(fig, "Só os Básicos perderam lucro em 2025", "01-lucro-por-categoria.png")

# 2. Básicos em 2025: margem e desconto por mês
m = indicadores(v25[v25["categoria"] == "Básicos"].groupby("mes"))
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
for coluna, cor, nome in [("margem", VERDE, "Margem bruta"), ("desconto", BARRO, "Desconto")]:
    ax.plot(MESES, m[coluna], color=cor, lw=2, marker="o", ms=6)
    ax.annotate(f"{nome}\n{br(m[coluna].iloc[-1])}%", (11, m[coluna].iloc[-1]), xytext=(12, 0),
                textcoords="offset points", va="center")
ax.axvline(1.5, color=APOIO, lw=1, ls=":")
ax.text(1.6, 12.9, "Início da campanha", color=APOIO, va="top")
ax.set_ylim(0, 13)
ax.set_xlim(-0.3, 12.6)
ax.yaxis.set_major_formatter(pct)
salvar(fig, "Básicos: a campanha de março baixou a margem até dezembro", "02-campanha-basicos.png")

# 3. Curva ABC
r = v25.groupby("cod_produto")["receita"].sum().sort_values(ascending=False)
acum = 100 * r.cumsum() / r.sum()
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
x = range(1, len(r) + 1)
ax.plot(x, acum, color=VERDE, lw=2)
inicio = 0
for classe, limite, alfa in [("A", 80, 0.30), ("B", 95, 0.18), ("C", 101, 0.08)]:
    fim = int((acum <= limite).sum())
    ax.fill_between(x[max(inicio - 1, 0):fim], acum.iloc[max(inicio - 1, 0):fim], color=VERDE, alpha=alfa, lw=0)
    ax.text((inicio + fim) / 2, 12, f"Classe {classe}\n{fim - inicio} produtos", ha="center", fontweight="bold")
    inicio = fim
ax.set_ylim(0, 104)
ax.set_xlim(0, len(r) + 2)
ax.yaxis.set_major_formatter(pct)
ax.set_xlabel("Produtos, do maior para o menor em receita")
ax.set_ylabel("Receita acumulada de 2025")
salvar(fig, "60 dos 290 produtos fazem 80% da receita", "03-curva-abc.png")

# 4. Desconto e margem por vendedor
g = indicadores(v25[v25["cod_vendedor"] != "NAO_INFORMADO"].groupby(["nome_loja", "nome_vendedor"])).reset_index()
fig, ax = plt.subplots(figsize=(9, 4.3), layout="constrained")
for loja, cor in [("Campinas", VERDE), ("Trindade", BARRO), ("Aparecida", IPE)]:
    d = g[g["nome_loja"].str.endswith(loja)]
    ax.scatter(d["desconto"], d["margem"], s=90, color=cor, edgecolor="white", lw=1.5, label=loja)
for d in g[g["desconto"] > 5].itertuples():
    ax.annotate(d.nome_vendedor, (d.desconto, d.margem), xytext=(9, 5 if d.nome_vendedor != "Thiago Moura" else -13), textcoords="offset points")
ax.legend(title="Loja", frameon=False, alignment="left")
ax.set_xlim(2, 18)
ax.set_ylim(8, 23)
ax.xaxis.set_major_formatter(pct)
ax.yaxis.set_major_formatter(pct)
ax.set_xlabel("Desconto sobre a receita de tabela, 2025")
ax.set_ylabel("Margem bruta, 2025")
salvar(fig, "Um vendedor de Trindade dá 15% de desconto e fica com 10% de margem", "04-vendedores.png")
print(f"Gráficos salvos em {IMAGENS}")
