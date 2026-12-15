-- Pergunta: como são as primeiras linhas da Silver?
SELECT left(serie, 40) AS serie, periodicidade, data, valor
FROM 'data/silver/observacoes.parquet'
ORDER BY data DESC
LIMIT 10;