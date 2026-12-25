"""
Gera a base fictícia do projeto: Casa Cerrado Materiais de Construção.

Cria 4 arquivos CSV (separador ";" e decimal ",", padrão brasileiro) em
dados/brutos: vendas.csv, produtos.csv, lojas.csv e vendedores.csv.

A base simula uma exportação real de sistema: traz sazonalidade, reajustes de
preço e custo, política de desconto por loja e também os problemas de
qualidade tratados na etapa de limpeza.

Como rodar, dentro da pasta do projeto:
    pip install -r requirements.txt
    python scripts/gerar_dados.py

A semente aleatória é fixa (SEED), então o resultado é sempre o mesmo.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

PASTA_SAIDA = Path(__file__).resolve().parent.parent / "dados" / "brutos"
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------
def cnpj_valido(base12: str) -> str:
    """Calcula os 2 dígitos verificadores e devolve o CNPJ formatado."""

    def digito(numeros, pesos):
        resto = sum(int(n) * p for n, p in zip(numeros, pesos)) % 11
        return "0" if resto < 2 else str(11 - resto)

    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    p2 = [6] + p1
    d1 = digito(base12, p1)
    d2 = digito(base12 + d1, p2)
    s = base12 + d1 + d2
    return f"{s[:2]}.{s[2:5]}.{s[5:8]}/{s[8:12]}-{s[12:]}"


# ---------------------------------------------------------------------------
# Lojas
# ---------------------------------------------------------------------------
lojas = pd.DataFrame(
    {
        "cod_loja": ["L01", "L02", "L03"],
        "nome_loja": ["Casa Cerrado Campinas", "Casa Cerrado Aparecida", "Casa Cerrado Trindade"],
        "cnpj": [cnpj_valido("184736250001"), cnpj_valido("184736250002"), cnpj_valido("184736250003")],
        "cidade": ["Goiânia", "Aparecida de Goiania", "Trindade"],  # erro proposital: sem acento
        "uf": ["GO", "GO", "GO"],
        "bairro": ["Setor Campinas", "Jardim Tiradentes", "Setor Maysa"],
        "data_inauguracao": ["2011-03-14", "2016-08-01", "2023-05-02"],
        "area_m2": [1850, 1400, 900],
    }
)
peso_loja = {"L01": 0.45, "L02": 0.35, "L03": 0.20}


# ---------------------------------------------------------------------------
# Vendedores
# ---------------------------------------------------------------------------
nomes = [
    "Ana Paula Rezende", "Carlos Henrique Borges", "Juliana Martins", "Ronaldo Pires",
    "Fernanda Lopes", "Marcos Vinícius Teles", "Patrícia Campos", "Diego Albuquerque",
    "Luciana Ferreira", "Thiago Moura", "Rafaela Duarte", "Edson Caldas",
]
vendedores = pd.DataFrame(
    {
        "cod_vendedor": [f"V{i:02d}" for i in range(1, 13)],
        "nome_vendedor": nomes,
        "cod_loja": ["L01"] * 5 + ["L02"] * 4 + ["L03"] * 3,
        "data_admissao": [
            "2012-02-01", "2014-07-15", "2018-03-05", "2019-10-01", "2022-01-10",
            "2016-08-01", "2017-05-02", "2020-09-14", "2023-02-06",
            "2023-05-02", "2023-05-02", "2023-11-06",
        ],
    }
)
# Erros propositais de digitação no cadastro
vendedores.loc[3, "nome_vendedor"] = "  RONALDO PIRES "
vendedores.loc[10, "nome_vendedor"] = "rafaela duarte"


# ---------------------------------------------------------------------------
# Fornecedores (alguns CNPJs começam com zero)
# ---------------------------------------------------------------------------
fornecedores = {
    "Cimentos Pireneus do Cerrado": cnpj_valido("012345670001"),
    "Aço Planalto Distribuidora": cnpj_valido("034567890001"),
    "Cerâmica Vale do Meia Ponte": cnpj_valido("223344550001"),
    "Hidrocentro Tubos e Conexões": cnpj_valido("087654320001"),
    "Elétrica Brasil Central": cnpj_valido("311122330001"),
    "Tintas Ipê Industrial": cnpj_valido("456789010001"),
    "Ferramentas Goiás Atacado": cnpj_valido("055667780001"),
    "Revest Pisos e Revestimentos": cnpj_valido("678901230001"),
    "Areal e Pedreira Rio dos Bois": cnpj_valido("009988770001"),
}

# ---------------------------------------------------------------------------
# Produtos
# categoria: (subcategorias com itens-base, unidade, faixa de preço, margem alvo,
#             fornecedores, quantidade típica por venda)
# ---------------------------------------------------------------------------
catalogo = {
    # cada item: (descrição, preço de tabela em R$, peso de popularidade)
    "Básicos": {
        "itens": {
            "Cimento": [("Cimento CP II-E 32 50kg", 38.9, 10), ("Cimento CP II-F 40 50kg", 41.5, 6), ("Cimento CP V ARI 40kg", 46.9, 2), ("Cimento Branco 1kg", 6.9, 1)],
            "Argamassa": [("Argamassa AC-I 20kg", 16.9, 4), ("Argamassa AC-II 20kg", 27.9, 3), ("Argamassa AC-III 20kg", 39.9, 2), ("Rejunte Flexível 1kg", 9.9, 2)],
            "Agregados": [("Areia Média m3", 165.0, 5), ("Areia Fina m3", 175.0, 2), ("Brita 1 m3", 189.0, 3), ("Brita 0 m3", 195.0, 1.5), ("Cal Hidratada 20kg", 19.9, 2)],
            "Aço": [("Vergalhão CA-50 8mm 12m", 42.9, 5), ("Vergalhão CA-50 10mm 12m", 64.9, 3), ("Vergalhão CA-60 5mm 12m", 19.9, 3), ("Tela Soldada 2x3m", 89.9, 1), ("Arame Recozido 1kg", 21.9, 2)],
            "Alvenaria": [("Tijolo Cerâmico 8 Furos (cento)", 89.0, 4), ("Bloco de Concreto 14x19x39", 4.9, 3), ("Bloco Estrutural 14x19x29", 5.9, 1.5)],
        },
        "margem": (0.15, 0.20),
        "forn": ["Cimentos Pireneus do Cerrado", "Aço Planalto Distribuidora", "Areal e Pedreira Rio dos Bois", "Cerâmica Vale do Meia Ponte"],
        "qtd": 12, "variantes": 3,
    },
    "Hidráulica": {
        "itens": {
            "Tubos": [("Tubo PVC Soldável 25mm 6m", 32.9, 4), ("Tubo PVC Soldável 50mm 6m", 79.9, 2), ("Tubo Esgoto 100mm 6m", 89.9, 2), ("Tubo PPR 25mm 3m", 39.9, 1)],
            "Conexões": [("Joelho 90 25mm", 1.9, 4), ("Tê Soldável 25mm", 2.5, 3), ("Luva 50mm", 4.9, 2), ("Registro de Gaveta 3/4", 59.9, 1.5), ("Adaptador Soldável 25mm", 2.9, 2)],
            "Reservatórios": [("Caixa d'Água 500L", 389.0, 1), ("Caixa d'Água 1000L", 549.0, 1), ("Caixa d'Água 310L", 299.0, 0.5)],
            "Metais": [("Torneira de Parede Cromada", 49.9, 1.5), ("Chuveiro Elétrico 5500W", 99.9, 2), ("Misturador Monocomando", 329.0, 0.5), ("Ducha Higiênica", 129.0, 1)],
        },
        "margem": (0.32, 0.40),
        "forn": ["Hidrocentro Tubos e Conexões"], "qtd": 4, "variantes": 4,
    },
    "Elétrica": {
        "itens": {
            "Fios e Cabos": [("Cabo Flexível 2,5mm 100m", 279.0, 2), ("Cabo Flexível 4mm 100m", 429.0, 1), ("Cabo Flexível 6mm 100m", 629.0, 0.6), ("Cabo PP 3x1,5mm m", 6.9, 1.5)],
            "Tomadas e Interruptores": [("Tomada 10A Branca", 12.9, 3), ("Tomada 20A Branca", 14.9, 2), ("Interruptor Simples", 11.9, 2), ("Interruptor Paralelo", 16.9, 1)],
            "Iluminação": [("Lâmpada LED 9W", 9.9, 3), ("Lâmpada LED 15W", 15.9, 2), ("Painel LED Embutir 24W", 49.9, 1), ("Refletor LED 50W", 69.9, 0.8)],
            "Proteção": [("Disjuntor DIN 20A", 19.9, 2), ("Disjuntor DIN 32A", 22.9, 1.5), ("Quadro de Distribuição 12", 89.9, 0.6), ("DPS 275V", 59.9, 0.6)],
        },
        "margem": (0.35, 0.42),
        "forn": ["Elétrica Brasil Central"], "qtd": 4, "variantes": 4,
    },
    "Tintas": {
        "itens": {
            "Tinta Acrílica": [("Tinta Acrílica Fosca 18L", 289.0, 2), ("Tinta Acrílica Premium 18L", 489.0, 1), ("Tinta Acrílica Semibrilho 3,6L", 119.0, 1)],
            "Látex e Massa": [("Tinta Látex PVA 18L", 169.0, 1.5), ("Massa Corrida 25kg", 69.9, 2), ("Massa Acrílica 25kg", 99.9, 1), ("Selador Acrílico 18L", 139.0, 1)],
            "Esmalte e Verniz": [("Esmalte Sintético 3,6L", 109.0, 0.8), ("Verniz Marítimo 3,6L", 129.0, 0.5), ("Fundo Preparador 3,6L", 79.9, 0.5)],
            "Acessórios de Pintura": [("Rolo de Lã 23cm", 29.9, 2), ("Trincha 3 pol", 14.9, 1.5), ("Fita Crepe 48mm", 12.9, 2), ("Lixa d'Água 220", 2.9, 2)],
        },
        "margem": (0.30, 0.38),
        "forn": ["Tintas Ipê Industrial"], "qtd": 2, "variantes": 4,
    },
    "Ferramentas": {
        "itens": {
            "Manuais": [("Martelo Unha 27mm", 39.9, 1), ("Trena 5m", 24.9, 1), ("Nível de Alumínio 40cm", 34.9, 0.6), ("Colher de Pedreiro 8 pol", 22.9, 1), ("Desempenadeira de Aço", 29.9, 0.6)],
            "Elétricas": [("Furadeira de Impacto 650W", 289.0, 0.5), ("Esmerilhadeira 4 1/2", 259.0, 0.5), ("Serra Circular 1400W", 549.0, 0.25), ("Parafusadeira 12V", 399.0, 0.4)],
            "Equipamentos": [("Carrinho de Mão 60L", 219.0, 0.5), ("Betoneira 150L", 2190.0, 0.08), ("Escada Alumínio 6 Degraus", 289.0, 0.3)],
        },
        "margem": (0.30, 0.38),
        "forn": ["Ferramentas Goiás Atacado"], "qtd": 1, "variantes": 4,
    },
    "Acabamento": {
        "itens": {
            "Pisos": [("Porcelanato 60x60 m2", 69.9, 2), ("Porcelanato 80x80 m2", 99.9, 1), ("Piso Cerâmico 45x45 m2", 34.9, 2), ("Piso Vinílico m2", 89.9, 0.5)],
            "Revestimentos": [("Revestimento Parede 32x57 m2", 44.9, 1.5), ("Pastilha de Vidro m2", 149.0, 0.3)],
            "Louças": [("Vaso Sanitário com Caixa Acoplada", 549.0, 0.5), ("Cuba de Apoio", 189.0, 0.4), ("Lavatório com Coluna", 219.0, 0.4)],
        },
        "margem": (0.26, 0.34),
        "forn": ["Revest Pisos e Revestimentos", "Cerâmica Vale do Meia Ponte"], "qtd": 10, "variantes": 5,
    },
    "Ferragens": {
        "itens": {
            "Fixação": [("Parafuso Sextavado 1/4 (cento)", 34.9, 1), ("Bucha 8mm (cento)", 12.9, 1.5), ("Prego 17x27 1kg", 19.9, 2), ("Prego 18x30 1kg", 21.9, 1.5)],
            "Fechaduras e Dobradiças": [("Fechadura Externa", 89.9, 0.6), ("Fechadura Interna", 59.9, 0.8), ("Dobradiça 3 pol (par)", 14.9, 1), ("Cadeado 40mm", 39.9, 0.6)],
        },
        "margem": (0.42, 0.50),
        "forn": ["Ferramentas Goiás Atacado"], "qtd": 3, "variantes": 4,
    },
}
marcas = ["Linha Econômica", "Linha Profissional", "Linha Premium", "Marca Própria Cerrado", "Importado"]

linhas_prod = []
seq = 1
for categoria, info in catalogo.items():
    for subcat, itens in info["itens"].items():
        for item, preco_base, peso in itens:
            n_var = int(rng.integers(2, info["variantes"] + 1))
            for v in range(n_var):
                marca = marcas[v % len(marcas)]
                fator = [0.85, 1.0, 1.30, 0.92, 1.15][v % 5]
                preco = round(preco_base * fator * rng.uniform(0.97, 1.03), 2)
                margem = rng.uniform(*info["margem"])
                if marca == "Linha Premium":
                    margem += 0.05
                if marca == "Marca Própria Cerrado":
                    margem += 0.08
                custo = round(preco * (1 - margem), 2)
                # Popularidade: peso do item x ruído de cauda longa; a linha econômica vende mais
                pop = peso * [1.6, 1.2, 0.5, 0.8, 0.4][v % 5] * float(rng.lognormal(0, 0.9))
                linhas_prod.append(
                    {
                        "cod_produto": f"CC{seq:05d}",
                        "descricao": f"{item} - {marca}",
                        "categoria": categoria,
                        "subcategoria": subcat,
                        "marca": marca,
                        "unidade": "M3" if "m3" in item else ("M2" if " m2" in item else ("M" if item.endswith(" m") else "UN")),
                        "preco_tabela": preco,
                        "custo_unitario": custo,
                        "fornecedor": (forn := str(rng.choice(info["forn"]))),
                        "cnpj_fornecedor": fornecedores[forn],
                        "data_cadastro": str(pd.Timestamp("2019-01-01") + pd.Timedelta(days=int(rng.integers(0, 1900))))[:10],
                        "_pop": pop,
                        "_qtd": info["qtd"] if preco_base < 150 else max(1, info["qtd"] // 4),
                    }
                )
                seq += 1

produtos = pd.DataFrame(linhas_prod)

# Cauda parada: cerca de 12% dos produtos param de vender em jul/2025
idx_mortos = produtos.sample(frac=0.12, random_state=SEED).index
produtos["_para_em"] = pd.NaT
produtos.loc[idx_mortos, "_para_em"] = pd.Timestamp("2025-07-01")
produtos.loc[idx_mortos, "_pop"] *= 0.15


# ---------------------------------------------------------------------------
# Vendas (uma linha por item vendido)
# ---------------------------------------------------------------------------
datas = pd.date_range("2024-01-01", "2025-12-31", freq="D")
datas = datas[datas.dayofweek < 6]  # loja fecha aos domingos

# Sazonalidade: obras aceleram na seca (mai a set) e desaceleram nas chuvas (dez a fev)
saz_mes = {1: 0.78, 2: 0.82, 3: 0.95, 4: 1.0, 5: 1.12, 6: 1.18, 7: 1.22, 8: 1.20, 9: 1.12, 10: 1.0, 11: 0.92, 12: 0.75}
saz_dia = {0: 1.15, 1: 1.05, 2: 1.0, 3: 1.0, 4: 1.05, 5: 0.7}

ITENS_POR_DIA_BASE = 155
registros = []
id_venda = 100000
prob_prod = produtos["_pop"].to_numpy() / produtos["_pop"].sum()
cod_prod = produtos["cod_produto"].to_numpy()
cat_prod = produtos["categoria"].to_numpy()
preco_tab = produtos["preco_tabela"].to_numpy()
custo_tab = produtos["custo_unitario"].to_numpy()
qtd_tip = produtos["_qtd"].to_numpy()
para_em = produtos["_para_em"].to_numpy()
vend_por_loja = vendedores.groupby("cod_loja")["cod_vendedor"].apply(list).to_dict()
formas = ["PIX", "Cartão de Crédito", "Cartão de Débito", "Boleto 28 dias", "Dinheiro"]
prob_formas = [0.34, 0.30, 0.14, 0.15, 0.07]

for data in datas:
    ano = data.year
    tendencia = 1.0 + (0.04 if ano == 2025 else 0.0) * (data.dayofyear / 365)
    n_itens = rng.poisson(ITENS_POR_DIA_BASE * saz_mes[data.month] * saz_dia[data.dayofweek] * tendencia)
    campanha = ano == 2025 and data.month >= 3  # campanha "Obra Fácil" a partir de mar/2025
    escolhidos = rng.choice(len(cod_prod), size=n_itens, p=prob_prod)
    lojas_dia = rng.choice(["L01", "L02", "L03"], size=n_itens, p=list(peso_loja.values()))
    i = 0
    while i < n_itens:
        tam = min(int(rng.integers(1, 5)), n_itens - i)
        loja = lojas_dia[i]
        vendedor = str(rng.choice(vend_por_loja[loja]))
        forma = str(rng.choice(formas, p=prob_formas))
        id_venda += 1
        for k in range(i, i + tam):
            p = escolhidos[k]
            if not pd.isna(para_em[p]) and data >= para_em[p]:
                continue
            cat = cat_prod[p]
            # Reajustes de 2025: custo dos Básicos subiu ~7%, preço só ~3%
            if ano == 2025:
                f_custo = 1.07 if cat == "Básicos" else 1.045
                f_preco = 1.03 if cat == "Básicos" else 1.05
            else:
                f_custo = f_preco = 1.0
            preco = preco_tab[p] * f_preco
            custo = custo_tab[p] * f_custo
            qtd = max(1, int(rng.poisson(qtd_tip[p])))
            if campanha and cat == "Básicos":
                qtd = int(round(qtd * 1.12))

            # Descontos
            desc = float(rng.choice([0, 0, 0, 0.02, 0.03, 0.05]))
            if campanha and cat == "Básicos":
                desc = float(rng.uniform(0.04, 0.07))
            if loja == "L03":
                desc += float(rng.choice([0, 0.03, 0.05]))
            if vendedor == "V12":
                desc += float(rng.uniform(0.06, 0.12))
            desc = round(min(desc, 0.30), 3)

            registros.append(
                (id_venda, data, loja, vendedor, cod_prod[p], qtd, round(preco, 2), desc, round(custo, 2), forma)
            )
        i += tam

vendas = pd.DataFrame(
    registros,
    columns=["id_venda", "data_venda", "cod_loja", "cod_vendedor", "cod_produto", "quantidade",
             "preco_unitario", "desconto_pct", "custo_unitario", "forma_pagamento"],
)
vendas.insert(0, "id_item", range(1, len(vendas) + 1))

# ---------------------------------------------------------------------------
# PROBLEMAS PROPOSITAIS (tratados em montar_sqlite.py e no Power Query)
# ---------------------------------------------------------------------------
n = len(vendas)

# 1) Devoluções: quantidade negativa (são legítimas, mas precisam de tratamento)
idx = rng.choice(n, size=int(n * 0.008), replace=False)
vendas.loc[idx, "quantidade"] = -vendas.loc[idx, "quantidade"].abs()

# 2) Outliers de digitação: quantidade multiplicada por 100
idx = rng.choice(n, size=12, replace=False)
vendas.loc[idx, "quantidade"] = vendas.loc[idx, "quantidade"].abs() * 100

# 3) Vendedor em branco
idx = rng.choice(n, size=int(n * 0.01), replace=False)
vendas.loc[idx, "cod_vendedor"] = None

# 4) Código de produto com espaço ou minúsculas
vendas["cod_produto"] = vendas["cod_produto"].astype(object)
idx = rng.choice(n, size=int(n * 0.02), replace=False)
vendas.loc[idx[: len(idx) // 2], "cod_produto"] = vendas.loc[idx[: len(idx) // 2], "cod_produto"].str.lower()
vendas.loc[idx[len(idx) // 2:], "cod_produto"] = vendas.loc[idx[len(idx) // 2:], "cod_produto"] + " "

# 5) Datas em dois formatos (o sistema antigo exportava dd/mm/aaaa)
vendas["data_venda"] = vendas["data_venda"].dt.strftime("%Y-%m-%d").astype(object)
idx = rng.choice(n, size=int(n * 0.15), replace=False)
vendas.loc[idx, "data_venda"] = pd.to_datetime(vendas.loc[idx, "data_venda"]).dt.strftime("%d/%m/%Y")

# 6) Preço gravado como texto com "R$"
vendas["preco_unitario"] = vendas["preco_unitario"].map(lambda x: f"{x:.2f}".replace(".", ",")).astype(object)
idx = rng.choice(n, size=int(n * 0.01), replace=False)
vendas.loc[idx, "preco_unitario"] = "R$ " + vendas.loc[idx, "preco_unitario"]

# 7) Linhas duplicadas (exportação repetida)
dup = vendas.sample(frac=0.006, random_state=SEED)
vendas = pd.concat([vendas, dup]).sort_values(["id_item"]).reset_index(drop=True)

# Problemas no cadastro de produtos
produtos_saida = produtos.drop(columns=["_pop", "_qtd", "_para_em"]).copy()
# 8) Categoria escrita de jeitos diferentes
idx = produtos_saida[produtos_saida["categoria"] == "Hidráulica"].sample(frac=0.3, random_state=1).index
produtos_saida.loc[idx, "categoria"] = "Hidraulica"
idx = produtos_saida[produtos_saida["categoria"] == "Elétrica"].sample(frac=0.2, random_state=2).index
produtos_saida.loc[idx, "categoria"] = "ELETRICA"
# 9) CNPJ do fornecedor sem pontuação e sem zero à esquerda (como se tivesse virado número no Excel)
idx = produtos_saida.sample(frac=0.25, random_state=3).index
produtos_saida.loc[idx, "cnpj_fornecedor"] = (
    produtos_saida.loc[idx, "cnpj_fornecedor"].str.replace(r"\D", "", regex=True).astype("int64").astype(str)
)
# 10) Custo em branco em alguns produtos do cadastro
idx = produtos_saida.sample(n=6, random_state=4).index
produtos_saida.loc[idx, "custo_unitario"] = np.nan

# ---------------------------------------------------------------------------
# Exportação
# ---------------------------------------------------------------------------
opcoes = {"sep": ";", "decimal": ",", "index": False, "encoding": "utf-8-sig"}
vendas.to_csv(PASTA_SAIDA / "vendas.csv", **opcoes)
produtos_saida.to_csv(PASTA_SAIDA / "produtos.csv", **opcoes)
lojas.to_csv(PASTA_SAIDA / "lojas.csv", **opcoes)
vendedores.to_csv(PASTA_SAIDA / "vendedores.csv", **opcoes)

print(f"vendas.csv: {len(vendas):,} linhas")
print(f"produtos.csv: {len(produtos_saida):,} linhas")
print(f"Arquivos salvos em {PASTA_SAIDA}")

# ---------------------------------------------------------------------------
# REGRAS EMBUTIDAS NA SIMULAÇÃO
# - Campanha "Obra Fácil": desde mar/2025, mais volume e 4% a 7% de desconto em Básicos.
# - Em 2025 o custo dos Básicos sobe 7% e o preço só 3%.
# - Loja 03 Trindade dá mais desconto; o vendedor V12 dá ainda mais.
# - Sazonalidade: pico de maio a setembro (seca) e queda de dezembro a fevereiro.
# - Cerca de 12% dos produtos param de vender a partir de jul/2025.
# - "Marca Própria Cerrado" e "Linha Premium" têm margem maior e vendem pouco.
# ---------------------------------------------------------------------------
