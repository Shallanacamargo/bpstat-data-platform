-- Warehouse: a máquina que corre as consultas.
-- XSMALL é a mais pequena e desliga-se ao fim de 60 segundos parada.
CREATE WAREHOUSE IF NOT EXISTS wh_bpstat
  WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;

CREATE DATABASE IF NOT EXISTS bpstat;
CREATE SCHEMA IF NOT EXISTS bpstat.gold;

USE WAREHOUSE wh_bpstat;
USE SCHEMA bpstat.gold;

-- Modelo em estrela (Kimball)
CREATE TABLE IF NOT EXISTS dim_serie (
  serie_key INTEGER PRIMARY KEY,
  descricao_completa VARCHAR,
  nome_curto VARCHAR,
  fonte VARCHAR,
  metrica VARCHAR,
  periodicidade VARCHAR,
  territorio VARCHAR,
  unidade_medida VARCHAR
);

CREATE TABLE IF NOT EXISTS dim_data (
  data_key INTEGER PRIMARY KEY,
  data DATE,
  ano INTEGER,
  trimestre INTEGER,
  mes INTEGER,
  ano_mes VARCHAR
);

CREATE TABLE IF NOT EXISTS fact_observacao (
  serie_key INTEGER REFERENCES dim_serie (serie_key),
  data_key INTEGER REFERENCES dim_data (data_key),
  valor DOUBLE
);

SHOW TABLES IN SCHEMA bpstat.gold;

-- Verificação: as três contagens esperadas são 2, 359 e 359.
SELECT
  (SELECT COUNT(*) FROM bpstat.gold.dim_serie) AS series,
  (SELECT COUNT(*) FROM bpstat.gold.fact_observacao) AS linhas_facto,
  (
    SELECT COUNT(*)
    FROM bpstat.gold.fact_observacao f
    JOIN bpstat.gold.dim_serie s ON f.serie_key = s.serie_key
    JOIN bpstat.gold.dim_data d ON f.data_key = d.data_key
  ) AS linhas_com_par;

-- Crescimento nominal do PIB face ao ano anterior.
-- QUALIFY filtra o resultado de uma window function, sem precisar de CTE.
SELECT
  d.ano,
  f.valor AS pib_milhoes_euros,
  ROUND(100 * (f.valor / LAG(f.valor) OVER (ORDER BY d.ano) - 1), 2) AS crescimento_pct
FROM bpstat.gold.fact_observacao f
JOIN bpstat.gold.dim_serie s ON f.serie_key = s.serie_key
JOIN bpstat.gold.dim_data d ON f.data_key = d.data_key
WHERE s.nome_curto = 'PIB a preços correntes'
QUALIFY crescimento_pct IS NOT NULL
ORDER BY d.ano DESC;