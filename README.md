# Curva ABC e margem de vendas no varejo

**A receita cresceu 7,2% em 2025 e o lucro bruto caiu 9,4%. Esta análise mostra onde a margem foi perdida e o que fazer para recuperá-la.**

Análise de dois anos de vendas da Casa Cerrado, uma rede fictícia com 3 lojas de materiais de construção na Grande Goiânia: 97 mil itens vendidos, 296 produtos e 12 vendedores. Empresa, pessoas e dados são fictícios.

![Captura da página Visão executiva no Power BI Desktop](imagens/painel-1-visao-executiva.png)

## O problema

A diretoria percebeu que as vendas subiram, mas sobrou menos dinheiro. As perguntas foram:

1. A empresa cresceu com lucro?
2. Quais produtos sustentam a receita, e quais sustentam o lucro?
3. Quais lojas e vendedores dão mais desconto, e quanto isso custa?
4. Em quais meses reforçar estoque e equipe?
5. O que está parado no mix?

## O que os dados mostram

| Indicador | 2024 | 2025 |
| --- | ---: | ---: |
| Receita líquida | R$ 13,05 mi | R$ 13,99 mi |
| Lucro bruto | R$ 3,11 mi | R$ 2,82 mi |
| Margem bruta | 23,8% | 20,2% |
| Desconto sobre a receita de tabela | 2,8% | 4,7% |

- **A perda está nos materiais básicos.** Cimento, aço, areia e tijolo são 57% da receita. A margem deles caiu de 15,7% para 9,3%, porque o custo subiu 7% e o preço apenas 3%.
- **A campanha de desconto não se pagou.** Ela começou em março e continuou até dezembro. Nesses meses, os Básicos venderam 12% mais unidades que em 2024 e deram 38% menos lucro.
- **Receita e lucro apontam produtos diferentes.** 60 produtos fazem 80% da receita. Outros 33 são classe B em receita, mas classe A em lucro, a maioria de elétrica, acabamento e hidráulica.
- **Trindade dá 2,5 vezes mais desconto.** Foram 9,1% em 2025, contra 3,6% nas outras lojas. Um único vendedor dá 15,2% e opera com margem de 10,0%.
- **As vendas ficam acima da média de maio a outubro**, com pico em julho e agosto, e **36 produtos** não venderam nada no segundo semestre de 2025.

![Variação do lucro bruto por categoria](imagens/01-lucro-por-categoria.png)

![Margem e desconto dos Básicos por mês](imagens/02-campanha-basicos.png)

![Curva ABC de receita](imagens/03-curva-abc.png)

![Desconto e margem por vendedor](imagens/04-vendedores.png)

## O painel

São 4 páginas com a mesma identidade: verde para resultado, cor de barro para perda e alerta, amarelo-ipê para destaque. Cada loja tem sempre a mesma cor.

| Curva ABC | Lojas e vendedores |
| --- | --- |
| ![Prévia da página Curva ABC](imagens/painel-2-curva-abc.png) | ![Prévia da página Lojas e vendedores](imagens/painel-3-lojas-e-vendedores.png) |

![Prévia da página Campanha e mix](imagens/painel-4-campanha-e-mix.png)

A Visão executiva é uma captura do Power BI Desktop. As outras três páginas são prévias do layout, montadas com os números deste projeto, e podem variar um pouco em fontes e espaçamentos.

## Recomendações

| Ação | Efeito estimado sobre 2025, com o mesmo volume |
| --- | --- |
| Encerrar a campanha dos Básicos ou restringir a produtos e prazo | Até R$ 287 mil em desconto extra de março a dezembro |
| Repassar aos Básicos o aumento de custo de 7% | Até R$ 311 mil |
| Exigir aprovação para desconto acima de 5%, começando por Trindade | R$ 83 mil só ao trazer o vendedor de maior desconto para o nível dos colegas de loja |

Os valores são simulações simples e não devem ser somados: preço maior ou desconto menor pode reduzir o volume vendido. Outras ações são montar kits de Básicos com hidráulica e elétrica, reforçar compras em abril e liquidar os 36 produtos parados.

## Como o projeto foi feito

1. **Limpeza (Power Query e Python):** 585 linhas duplicadas, datas em dois formatos, preços gravados como texto, códigos fora do padrão e 12 quantidades digitadas 100 vezes maiores.
2. **Consultas (SQL):** 8 perguntas de negócio em SQLite, com JOIN, CTE, HAVING, CASE e funções de janela.
3. **Curva ABC (Excel):** classificação por fórmulas, com limites editáveis.
4. **Modelo e painel (Power BI):** esquema estrela com 1 tabela fato e 4 dimensões, 32 medidas DAX (24 de análise e 8 de apoio visual) e 4 páginas.

As decisões de tratamento estão comentadas em [`scripts/montar_sqlite.py`](scripts/montar_sqlite.py) e nas etapas do Power Query. Usei IA como apoio na construção do código e do painel.

## Estrutura

```text
dados/brutos/    4 CSVs como saíram do sistema, com os problemas de qualidade
dados/           banco SQLite já tratado
sql/             8 consultas, uma por pergunta de negócio
excel/           curva ABC com fórmulas
powerbi/         projeto do Power BI (.pbip), com modelo e relatório em texto
scripts/         geração da base, limpeza, planilha, gráficos e conferência
docs/            números de conferência entre SQL e Power BI
imagens/         gráficos, captura e prévias do painel usados neste README
```

## Como abrir o painel

1. Instale a versão atual do [Power BI Desktop](https://www.microsoft.com/pt-br/power-platform/products/power-bi/desktop).
2. Baixe o repositório em **Code > Download ZIP** e extraia em uma pasta de caminho curto, como `C:\Projetos`.
3. Abra `powerbi/CasaCerrado.pbip` e clique em **Atualizar**. Se o Power BI pedir credenciais, escolha **Anônimo**.

Os dados vêm deste repositório. Para usar os arquivos do computador, troque o parâmetro `FonteDados` pelo caminho da pasta `dados\brutos\`, com a barra no final.

## Como reproduzir

```bash
pip install -r requirements.txt
python scripts/gerar_dados.py
python scripts/montar_sqlite.py
python scripts/gerar_planilha_abc.py
python scripts/gerar_graficos.py
python scripts/conferir_numeros.py
```

## Autor

Vitor Argolo, em transição da área administrativa para análise de dados. [GitHub](https://github.com/VitorArgolo-BI)
