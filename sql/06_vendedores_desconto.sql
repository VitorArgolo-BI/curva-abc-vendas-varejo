-- Pergunta: quais vendedores deram mais de 5% de desconto em 2025?
-- WHERE filtra as linhas antes do agrupamento; HAVING filtra os grupos depois da soma.
SELECT
    vd.nome_vendedor,
    vd.cod_loja,
    ROUND(SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct)), 2)   AS receita_liquida,
    ROUND(100.0 * (1 - SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct))
        / SUM(v.quantidade * v.preco_unitario)), 1)                         AS desconto_pct,
    ROUND(100.0 * (1 - SUM(v.quantidade * v.custo_unitario)
        / SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct))), 1)  AS margem_bruta_pct
FROM vendas AS v
JOIN vendedores AS vd ON vd.cod_vendedor = v.cod_vendedor
WHERE v.data_venda BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY vd.nome_vendedor, vd.cod_loja
HAVING 1 - SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct))
         / SUM(v.quantidade * v.preco_unitario) > 0.05
ORDER BY desconto_pct DESC;
