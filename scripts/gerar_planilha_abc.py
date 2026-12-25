"""
Monta excel/curva_abc_2025.xlsx: a curva ABC feita com fórmulas do Excel.

Os valores por produto vêm do banco; percentuais, acumulados, classes e resumo
são fórmulas, para que a lógica possa ser conferida célula a célula.

Como rodar, depois de montar_sqlite.py:
    python scripts/gerar_planilha_abc.py
"""

import sqlite3
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

RAIZ = Path(__file__).resolve().parent.parent
CONSULTA = (RAIZ / "sql" / "03_curva_abc_2025.sql").read_text(encoding="utf-8")

with sqlite3.connect(RAIZ / "dados" / "casa_cerrado.db") as con:
    df = pd.read_sql(CONSULTA, con)[["cod_produto", "descricao", "categoria", "receita", "lucro"]]

AZUL = PatternFill("solid", fgColor="1F4E79")
CLARO = PatternFill("solid", fgColor="DCEBFB")
MOEDA, PCT = '"R$" #,##0', "0.0%"


def cabecalho(aba, linha, titulos):
    for col, titulo in enumerate(titulos, 1):
        celula = aba.cell(linha, col, titulo)
        celula.font = Font(name="Calibri", bold=True, color="FFFFFF")
        celula.fill = AZUL
        celula.alignment = Alignment(wrap_text=True, vertical="center")


wb = Workbook()
resumo = wb.active
resumo.title = "Resumo"
abc = wb.create_sheet("Curva ABC")
n = len(df) + 1

# Aba com um produto por linha, do maior para o menor em receita
cabecalho(abc, 1, ["Posição", "Código", "Produto", "Categoria", "Receita 2025", "Lucro bruto 2025", "Margem %",
                   "% da receita", "% acumulado receita", "Classe por receita", "% acumulado lucro", "Classe por lucro"])
for i, linha in enumerate(df.itertuples(index=False), 2):
    abc.append([
        i - 1, *linha,
        f"=F{i}/E{i}",
        f"=E{i}/SUM($E$2:$E${n})",
        f"=SUM($E$2:E{i})/SUM($E$2:$E${n})",
        f'=IF(I{i}<=Resumo!$B$5,"A",IF(I{i}<=Resumo!$B$6,"B","C"))',
        f'=SUMIF($F$2:$F${n},">="&F{i})/SUM($F$2:$F${n})',
        f'=IF(K{i}<=Resumo!$B$5,"A",IF(K{i}<=Resumo!$B$6,"B","C"))',
    ])
    for col, formato in {"E": MOEDA, "F": MOEDA, "G": PCT, "H": PCT, "I": PCT, "K": PCT}.items():
        abc[f"{col}{i}"].number_format = formato
for col, largura in zip("ABCDEFGHIJKL", [9, 11, 52, 14, 15, 15, 10, 11, 12, 11, 12, 11]):
    abc.column_dimensions[col].width = largura
abc.row_dimensions[1].height = 32
abc.freeze_panes = "D2"
abc.auto_filter.ref = f"A1:L{n}"

# Resumo com os limites editáveis
resumo["A1"] = "Curva ABC de 2025: Casa Cerrado"
resumo["A1"].font = Font(name="Calibri", bold=True, size=14)
resumo["A2"] = "Empresa e dados fictícios. Altere os limites em azul e a classificação é recalculada."
cabecalho(resumo, 4, ["Limite", "Valor"])
for linha, (nome, valor) in enumerate([("Classe A até", 0.80), ("Classe B até", 0.95)], 5):
    resumo.cell(linha, 1, nome)
    celula = resumo.cell(linha, 2, valor)
    celula.number_format, celula.fill = "0%", CLARO

cabecalho(resumo, 8, ["Classe por receita", "Produtos", "% dos produtos", "Receita", "% da receita", "Lucro bruto", "Margem %"])
for linha, classe in enumerate("ABC", 9):
    resumo.append([
        classe,
        f"=COUNTIF('Curva ABC'!$J$2:$J${n},A{linha})", f"=B{linha}/B$12",
        f"=SUMIF('Curva ABC'!$J$2:$J${n},A{linha},'Curva ABC'!$E$2:$E${n})", f"=D{linha}/D$12",
        f"=SUMIF('Curva ABC'!$J$2:$J${n},A{linha},'Curva ABC'!$F$2:$F${n})", f"=F{linha}/D{linha}",
    ])
resumo.append(["Total", "=SUM(B9:B11)", "=SUM(C9:C11)", "=SUM(D9:D11)", "=SUM(E9:E11)", "=SUM(F9:F11)", "=F12/D12"])

cabecalho(resumo, 15, ["Classe por receita", "Classe A por lucro", "Classe B por lucro", "Classe C por lucro"])
for linha, classe in enumerate("ABC", 16):
    resumo.cell(linha, 1, classe)
    for col, lucro in enumerate("ABC", 2):
        resumo.cell(linha, col, f"=COUNTIFS('Curva ABC'!$J$2:$J${n},$A{linha},'Curva ABC'!$L$2:$L${n},\"{lucro}\")")
for linha in range(9, 13):
    for col, formato in {"C": PCT, "D": MOEDA, "E": PCT, "F": MOEDA, "G": PCT}.items():
        resumo[f"{col}{linha}"].number_format = formato
    if linha == 12:
        for col in "ABCDEFG":
            resumo[f"{col}{linha}"].font = Font(name="Calibri", bold=True)
for col, largura in zip("ABCDEFG", [20, 18, 18, 18, 14, 16, 11]):
    resumo.column_dimensions[col].width = largura

# Gráfico de Pareto: receita em colunas e acumulado em linha
barras = BarChart()
barras.title = "Pareto da receita de 2025"
barras.add_data(Reference(abc, min_col=5, min_row=1, max_row=n), titles_from_data=True)
barras.y_axis.title, barras.x_axis.title = "Receita (R$)", "Posição do produto"
barras.y_axis.number_format = "#,##0"
barras.set_categories(Reference(abc, min_col=1, min_row=2, max_row=n))
barras.x_axis.tickLblSkip = 20
linha_acum = LineChart()
linha_acum.add_data(Reference(abc, min_col=9, min_row=1, max_row=n), titles_from_data=True)
linha_acum.y_axis.axId = 200
linha_acum.y_axis.crosses = "max"
linha_acum.y_axis.number_format = "0%"
linha_acum.y_axis.scaling.min, linha_acum.y_axis.scaling.max = 0, 1
for eixo in (barras.x_axis, barras.y_axis, linha_acum.y_axis):
    eixo.delete = False
barras.gapWidth = 20
barras += linha_acum
barras.width, barras.height, barras.legend.position = 24, 10, "b"
resumo.add_chart(barras, "A21")

destino = RAIZ / "excel" / "curva_abc_2025.xlsx"
destino.parent.mkdir(exist_ok=True)
wb.save(destino)
print(f"Planilha criada em {destino}")
