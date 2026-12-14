-- Pergunta: quanto cresceu o PIB face ao ano anterior?
WITH pib AS (
  SELECT data, valor
  FROM 'data/silver/observacoes.parquet'
  WHERE serie LIKE 'Produto interno bruto%'
)
SELECT year(data) AS ano,
       valor,
       LAG(valor) OVER (ORDER BY data) AS ano_anterior,
       ROUND(100.0 * (valor - LAG(valor) OVER (ORDER BY data))
             / LAG(valor) OVER (ORDER BY data), 2) AS variacao_pct
FROM pib
ORDER BY data DESC
LIMIT 15;