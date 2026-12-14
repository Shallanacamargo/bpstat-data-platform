-- Pergunta: que séries tenho, com que frequência e que período cobrem?
SELECT serie, periodicidade,
       COUNT(*) AS linhas,
       MIN(data) AS inicio,
       MAX(data) AS fim
FROM 'data/silver/observacoes.parquet'
GROUP BY serie, periodicidade
ORDER BY linhas DESC;