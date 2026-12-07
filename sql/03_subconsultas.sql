-- Activos por encima de la media (esperado: 4)
SELECT asset, TRY_CAST(score AS DOUBLE) AS score
FROM activos
WHERE TRY_CAST(score AS DOUBLE) > (SELECT AVG(TRY_CAST(score AS DOUBLE)) FROM activos)
ORDER BY asset;

-- Activos con incidencias abiertas (esperado: 3)
SELECT asset
FROM activos
WHERE asset in (SELECT asset FROM incidencias WHERE estado = 'abierta')
ORDER BY asset;

-- Activos sin incidencias (esperado: 6)
SELECT a.asset
FROM activos AS a
WHERE NOT EXISTS (
    SELECT 1 FROM incidencias AS i
    WHERE a.asset = i.asset
)
ORDER BY a.asset;

-- Activos con su número de incidencias (esperado: 10 filas)
SELECT a.asset,
       TRY_CAST(a.score AS DOUBLE) AS score,
       COALESCE(r.total, 0) AS incidencias
FROM activos AS a
LEFT JOIN (
    SELECT asset, COUNT(*) AS total
    FROM incidencias
    GROUP BY asset
) AS r ON a.asset = r.asset
ORDER BY a.asset;

-- Score medio sin fan-out (esperado: 90.81)
SELECT ROUND(AVG(TRY_CAST(a.score AS DOUBLE)), 2) AS media
FROM activos AS a
LEFT JOIN (
    SELECT asset, COUNT(*) AS total
    FROM incidencias
    GROUP BY asset
) AS r ON a.asset = r.asset;

-- Score medio: activos con y sin incidencias (esperado: 2 filas)
SELECT CASE WHEN r.total IS NULL THEN 'sin incidencias' ELSE 'con incidencias' END AS grupo,
       COUNT(*) AS activos,
       ROUND(AVG(TRY_CAST(a.score AS DOUBLE)), 2) AS score_medio
FROM activos AS a
LEFT JOIN (
        SELECT asset, COUNT(*) AS total
    FROM incidencias
    GROUP BY asset
) AS r ON a.asset = r.asset
GROUP BY grupo
ORDER BY grupo