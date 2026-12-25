-- Pergunta: a empresa cresceu com lucro?
-- Mostra receita líquida, CMV, lucro bruto, margem bruta % e desconto % por ano.
WITH base AS (
    SELECT
        strftime('%Y', data_venda)                          AS ano,
        quantidade * preco_unitario                         AS receita_tabela,
        quantidade * preco_unitario * (1 - desconto_pct)    AS receita_liquida,
        quantidade * custo_unitario                         AS cmv
    FROM vendas
)
SELECT
    ano,
    ROUND(SUM(receita_liquida), 2)                                      AS receita_liquida,
    ROUND(SUM(cmv), 2)                                                  AS cmv,
    ROUND(SUM(receita_liquida) - SUM(cmv), 2)                           AS lucro_bruto,
    ROUND(100.0 * (1 - SUM(cmv) / SUM(receita_liquida)), 1)             AS margem_bruta_pct,
    ROUND(100.0 * (1 - SUM(receita_liquida) / SUM(receita_tabela)), 1)  AS desconto_pct
FROM base
GROUP BY ano
ORDER BY ano;
