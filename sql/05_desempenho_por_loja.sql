-- Pergunta: a loja de Trindade é tão rentável quanto as outras?
-- O desconto é ponderado pelo valor: quanto da receita de tabela foi abatido.
SELECT
    l.nome_loja,
    strftime('%Y', v.data_venda)                                            AS ano,
    ROUND(SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct)), 2)   AS receita_liquida,
    ROUND(100.0 * (1 - SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct))
        / SUM(v.quantidade * v.preco_unitario)), 1)                         AS desconto_pct,
    ROUND(100.0 * (1 - SUM(v.quantidade * v.custo_unitario)
        / SUM(v.quantidade * v.preco_unitario * (1 - v.desconto_pct))), 1)  AS margem_bruta_pct
FROM vendas AS v
JOIN lojas AS l ON l.cod_loja = v.cod_loja
GROUP BY l.nome_loja, ano
ORDER BY l.nome_loja, ano;
