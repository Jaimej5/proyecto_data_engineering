-- Incidencias por activo con CTE (esperado: 10 filas)
WITH IncidenciasPorActivo AS (
    SELECT asset, COUNT(*) AS total
    FROM incidencias
    GROUP BY asset
)
SELECT a.asset, COALESCE(r.total, 0) AS incidencias
FROM activos AS a
LEFT JOIN IncidenciasPorActivo AS r ON a.asset = r.asset
ORDER BY a.asset;

-- Filas en cada paso: leídas, limpias y válidas (esperado: 10, 9, 6)
WITH limpios AS (
    SELECT DISTINCT
           TRIM(asset) AS asset,
           LOWER(TRIM(status)) AS status,
           TRY_CAST(score AS DOUBLE) AS score
    FROM activos
),
validos AS (
    SELECT *
    FROM limpios
    WHERE score IS NOT NULL
      AND status IN ('production', 'development', 'disuse/inactive')
)
SELECT (SELECT COUNT(*) FROM activos) AS leidas,
       (SELECT COUNT(*) FROM limpios) AS limpios,
       (SELECT COUNT(*) FROM validos) AS validos;

-- Score medio con y sin incidencias, con datos limpios (esperado: 2 filas)
WITH limpios AS (
    SELECT DISTINCT
           TRIM(asset) AS asset,
           LOWER(TRIM(status)) AS status,
           TRY_CAST(score AS DOUBLE) AS score
    FROM activos
),
validos AS (
    SELECT *
    FROM limpios
    WHERE score IS NOT NULL
      AND status IN ('production', 'development', 'disuse/inactive')
),
incidencias_por_activo AS (
    SELECT asset, COUNT(*) AS total
    FROM incidencias
    GROUP BY asset
)
SELECT CASE WHEN r.total IS NULL THEN 'sin incidencias' ELSE 'con incidencias' END AS grupo,
       COUNT(*) AS activos,
       ROUND(AVG(v.score), 2) AS score_medio
FROM validos AS v
LEFT JOIN incidencias_por_activo AS r ON v.asset = r.asset
GROUP BY grupo
ORDER BY grupo