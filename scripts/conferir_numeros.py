"""
Gera docs/numeros_de_conferencia.md com os totais calculados em SQL.

Servem para conferir o painel: cada número deve bater com a medida de mesmo
nome no Power BI, usando os mesmos filtros.

Como rodar, depois de montar_sqlite.py:
    python scripts/conferir_numeros.py
"""

import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MEDIDAS = """
    SUM(quantidade * preco_unitario * (1 - desconto_pct)),
    SUM(quantidade * preco_unitario * (1 - desconto_pct) - quantidade * custo_unitario),
    100.0 * (1 - SUM(quantidade * custo_unitario) / SUM(quantidade * preco_unitario * (1 - desconto_pct))),
    100.0 * (1 - SUM(quantidade * preco_unitario * (1 - desconto_pct)) / SUM(quantidade * preco_unitario)),
    SUM(quantidade * preco_unitario * (1 - desconto_pct)) / COUNT(DISTINCT id_venda)
"""
VISOES = [
    ("Total por ano", "Ano", "strftime('%Y', data_venda)", "1 = 1"),
    ("Meses de 2024", "Mês", "strftime('%m', data_venda)", "data_venda < '2025-01-01'"),
    ("Meses de 2025", "Mês", "strftime('%m', data_venda)", "data_venda >= '2025-01-01'"),
    ("Lojas em 2025", "Loja", "nome_loja", "data_venda >= '2025-01-01'"),
    ("Categorias em 2025", "Categoria", "categoria", "data_venda >= '2025-01-01'"),
    ("Vendedores em 2025", "Vendedor", "nome_vendedor", "data_venda >= '2025-01-01'"),
]


def br(valor, casas):
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


texto = ["# Números de conferência", "",
         "Calculados em SQL sobre `dados/casa_cerrado.db`. Compare com as medidas do Power BI, usando os mesmos filtros.", ""]
with sqlite3.connect(RAIZ / "dados" / "casa_cerrado.db") as con:
    for titulo, rotulo, campo, filtro in VISOES:
        texto += [f"## {titulo}", "",
                  f"| {rotulo} | Receita Líquida (R$) | Lucro Bruto (R$) | Margem Bruta % | Desconto % | Ticket Médio (R$) |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"]
        consulta = f"""SELECT {campo}, {MEDIDAS}
            FROM vendas
            JOIN (SELECT cod_produto, categoria FROM produtos) USING (cod_produto)
            JOIN (SELECT cod_vendedor, nome_vendedor FROM vendedores) USING (cod_vendedor)
            JOIN (SELECT cod_loja, nome_loja FROM lojas) USING (cod_loja)
            WHERE {filtro} GROUP BY 1 ORDER BY 1"""
        for nome, receita, lucro, margem, desconto, ticket in con.execute(consulta):
            texto.append(f"| {nome} | {br(receita, 0)} | {br(lucro, 0)} | {br(margem, 1)} | {br(desconto, 1)} | {br(ticket, 2)} |")
        texto.append("")

destino = RAIZ / "docs" / "numeros_de_conferencia.md"
destino.parent.mkdir(exist_ok=True)
destino.write_text("\n".join(texto), encoding="utf-8")
print(f"Conferência salva em {destino}")
