-- Pergunta: qual foi o efeito da campanha de desconto nos Básicos, iniciada em março de 2025?
-- Compara os mesmos meses (março a dezembro) nos dois anos, para não confundir campanha com sazonalidade.
SELECT
    strftime('%Y', v.data_venda)                                            AS ano,
    SUM(v.quantidade)                                                       AS unidades,
    ROUND(100.0 * (1 - SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct))
        / SUM(v.quantidade * v.preco_unitario)), 1)                         AS desconto_pct,
    ROUND(SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct)), 2)   AS receita_liquida,
    ROUND(SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct)
        - v.quantidade * v.custo_unitario), 2)                              AS lucro_bruto
FROM vendas AS v
JOIN produtos AS p ON p.cod_produto = v.cod_produto
WHERE p.categoria = 'Básicos'
  AND strftime('%m', v.data_venda) BETWEEN '03' AND '12'
GROUP BY ano
ORDER BY ano;
