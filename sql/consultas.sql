-- Consultas de exemplo no banco dados/indicadores.db
-- Para rodar: abra o arquivo no DB Browser for SQLite, ou use python -c com sqlite3.

-- 1) Inflação somada por ano (aproximação simples; o acumulado exato está no pipeline)
SELECT substr(data, 1, 4)   AS ano,
       ROUND(SUM(valor), 2) AS ipca_soma_mensal
FROM indicadores
WHERE serie = 'ipca'
GROUP BY ano
ORDER BY ano;

-- 2) Os 5 meses de maior inflação
SELECT data, valor AS ipca_mes
FROM indicadores
WHERE serie = 'ipca'
ORDER BY valor DESC
LIMIT 5;

-- 3) Meses com deflação (IPCA negativo)
SELECT data, valor
FROM indicadores
WHERE serie = 'ipca' AND valor < 0
ORDER BY data;

-- 4) Dólar médio e máximo por ano
SELECT substr(data, 1, 4)   AS ano,
       ROUND(AVG(valor), 2) AS dolar_medio,
       ROUND(MAX(valor), 2) AS dolar_maximo
FROM indicadores
WHERE serie = 'dolar'
GROUP BY ano
ORDER BY ano;

-- 5) Selic x IPCA lado a lado no mesmo mês (JOIN da tabela com ela mesma)
SELECT s.data,
       s.valor AS selic_mes,
       i.valor AS ipca_mes,
       ROUND(s.valor - i.valor, 2) AS diferenca
FROM indicadores AS s
JOIN indicadores AS i ON i.data = s.data AND i.serie = 'ipca'
WHERE s.serie = 'selic'
ORDER BY s.data DESC
LIMIT 12;
