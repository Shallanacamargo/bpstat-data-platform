-- Pergunta: qual a tendência da série mensal, suavizada em 12 meses?
WITH mensal AS (
  SELECT data, valor
  FROM 'data/silver/observacoes.parquet'
  WHERE periodicidade = 'Mensal'
)
SELECT data,
       valor,
       ROUND(AVG(valor) OVER (
         ORDER BY data ROWS BETWEEN 11 PRECEDING AND CURRENT ROW
       ), 3) AS media_12m
FROM mensal
ORDER BY data DESC
LIMIT 24;