-- Pergunta: quais produtos sustentam a receita e quais sustentam o lucro?
-- Classifica cada produto em A (até 80% do acumulado), B (até 95%) ou C, por receita e por lucro.
WITH produto AS (
    SELECT
        p.cod_produto,
        p.descricao,
        p.categoria,
        SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct)) AS receita,
        SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct)
            - v.quantidade * v.custo_unitario)                      AS lucro
    FROM vendas AS v
    JOIN produtos AS p ON p.cod_produto = v.cod_produto
    WHERE v.data_venda BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY p.cod_produto, p.descricao, p.categoria
),
acumulado AS (
    SELECT
        *,
        SUM(receita) OVER (ORDER BY receita DESC, cod_produto) / SUM(receita) OVER () AS acum_receita,
        SUM(lucro)   OVER (ORDER BY lucro DESC, cod_produto)   / SUM(lucro)   OVER () AS acum_lucro
    FROM produto
)
SELECT
    cod_produto,
    descricao,
    categoria,
    ROUND(receita, 2)              AS receita,
    ROUND(lucro, 2)                AS lucro,
    ROUND(100.0 * acum_receita, 1) AS acumulado_receita_pct,
    CASE WHEN acum_receita <= 0.80 THEN 'A' WHEN acum_receita <= 0.95 THEN 'B' ELSE 'C' END AS classe_receita,
    CASE WHEN acum_lucro   <= 0.80 THEN 'A' WHEN acum_lucro   <= 0.95 THEN 'B' ELSE 'C' END AS classe_lucro
FROM acumulado
ORDER BY receita DESC;
