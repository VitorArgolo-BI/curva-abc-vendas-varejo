-- Pergunta: quais produtos do cadastro não venderam nada de julho a dezembro de 2025?
-- O filtro de data fica no ON. No WHERE, ele eliminaria justamente os produtos sem venda.
SELECT
    p.cod_produto,
    p.descricao,
    p.categoria,
    p.marca
FROM produtos AS p
LEFT JOIN vendas AS v
    ON  v.cod_produto = p.cod_produto
    AND v.data_venda BETWEEN '2025-07-01' AND '2025-12-31'
WHERE v.cod_produto IS NULL
ORDER BY p.categoria, p.descricao;
