-- Pergunta: em quais meses a empresa vende mais?
-- Uma linha por mês, com os dois anos lado a lado e a variação.
WITH mensal AS (
    SELECT
        strftime('%m', data_venda)                          AS mes,
        strftime('%Y', data_venda)                          AS ano,
        quantidade * preco_unitario * (1 - desconto_pct)    AS receita
    FROM vendas
)
SELECT
    mes,
    ROUND(SUM(CASE WHEN ano = '2024' THEN receita ELSE 0 END), 2) AS receita_2024,
    ROUND(SUM(CASE WHEN ano = '2025' THEN receita ELSE 0 END), 2) AS receita_2025,
    ROUND(100.0 * (SUM(CASE WHEN ano = '2025' THEN receita ELSE 0 END)
        / SUM(CASE WHEN ano = '2024' THEN receita ELSE 0 END) - 1), 1) AS variacao_pct
FROM mensal
GROUP BY mes
ORDER BY mes;
