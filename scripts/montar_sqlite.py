"""
Limpa os dados brutos e monta o banco SQLite usado nas consultas SQL.

As regras são as mesmas aplicadas no Power Query do relatório, para que os
números do SQL e do Power BI possam ser comparados.

Como rodar, depois de gerar_dados.py:
    python scripts/montar_sqlite.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados" / "brutos"
DESTINO = RAIZ / "dados" / "casa_cerrado.db"

ler = {"sep": ";", "decimal": ",", "encoding": "utf-8-sig"}

# Vendas
v = pd.read_csv(BRUTOS / "vendas.csv", dtype=str, **ler)
v = v.drop_duplicates()
v["cod_produto"] = v["cod_produto"].str.strip().str.upper()
# Cada formato de data é convertido em separado: ler tudo com dayfirst=True trocaria
# dia e mês também nas datas aaaa-mm-dd
com_barra = v["data_venda"].str.contains("/")
v["data_venda"] = (
    pd.to_datetime(v["data_venda"].where(com_barra), format="%d/%m/%Y")
    .fillna(pd.to_datetime(v["data_venda"].where(~com_barra), format="%Y-%m-%d"))
    .dt.strftime("%Y-%m-%d")
)
v["preco_unitario"] = v["preco_unitario"].str.replace("R$ ", "", regex=False)
for col in ["quantidade", "preco_unitario", "desconto_pct", "custo_unitario"]:
    v[col] = pd.to_numeric(v[col].str.replace(",", ".", regex=False))
v["cod_vendedor"] = v["cod_vendedor"].fillna("NAO_INFORMADO")
# Erro de digitação: a maior quantidade legítima de um item fica perto de 30 unidades,
# e os 12 lançamentos com 100 ou mais são valores multiplicados por 100.
v = v[v["quantidade"].abs() < 100]

# Produtos
p = pd.read_csv(BRUTOS / "produtos.csv", dtype={"cnpj_fornecedor": str}, **ler)
p["categoria"] = p["categoria"].replace({"Hidraulica": "Hidráulica", "ELETRICA": "Elétrica"})
digitos = p["cnpj_fornecedor"].str.replace(r"\D", "", regex=True).str.zfill(14)
p["cnpj_fornecedor"] = (
    digitos.str[:2] + "." + digitos.str[2:5] + "." + digitos.str[5:8] + "/" + digitos.str[8:12] + "-" + digitos.str[12:]
)

# Lojas e vendedores
lj = pd.read_csv(BRUTOS / "lojas.csv", **ler)
lj["cidade"] = lj["cidade"].replace({"Aparecida de Goiania": "Aparecida de Goiânia"})
vd = pd.read_csv(BRUTOS / "vendedores.csv", **ler)
vd["nome_vendedor"] = vd["nome_vendedor"].str.strip().str.title()
# Vendas sem vendedor continuam na análise, ligadas a um cadastro "Não Informado"
vd.loc[len(vd)] = ["NAO_INFORMADO", "Não Informado", None, None]

DESTINO.unlink(missing_ok=True)
with sqlite3.connect(DESTINO) as con:
    v.to_sql("vendas", con, index=False)
    p.to_sql("produtos", con, index=False)
    lj.to_sql("lojas", con, index=False)
    vd.to_sql("vendedores", con, index=False)

print(f"Banco criado em {DESTINO} com {len(v):,} linhas de vendas")
