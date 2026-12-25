-- Pergunta: em qual categoria a margem caiu?
-- Compara 2024 e 2025 lado a lado usando agregação condicional (CASE dentro do SUM).
WITH base AS (
    SELECT
        p.categoria,
        strftime('%Y', v.data_venda)                            AS ano,
        v.quantidade * v.preco_unitario * (1 - v.desconto_pct)  AS receita,
        v.quantidade * v.custo_unitario                         AS cmv
    FROM vendas AS v
    JOIN produtos AS p ON p.cod_produto = v.cod_produto
)
SELECT
    categoria,
    ROUND(SUM(CASE WHEN ano = '2025' THEN receita ELSE 0 END), 2)       AS receita_2025,
    ROUND(100.0 * (1 - SUM(CASE WHEN ano = '2024' THEN cmv ELSE 0 END)
        / SUM(CASE WHEN ano = '2024' THEN receita ELSE 0 END)), 1)      AS margem_2024_pct,
    ROUND(100.0 * (1 - SUM(CASE WHEN ano = '2025' THEN cmv ELSE 0 END)
        / SUM(CASE WHEN ano = '2025' THEN receita ELSE 0 END)), 1)      AS margem_2025_pct,
    ROUND(SUM(CASE WHEN ano = '2025' THEN receita - cmv ELSE 0 END)
        - SUM(CASE WHEN ano = '2024' THEN receita - cmv ELSE 0 END), 2) AS variacao_lucro
FROM base
GROUP BY categoria
ORDER BY variacao_lucro;
