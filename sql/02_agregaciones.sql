-- Incidencias por estado (abierta 5, cerrada 3)
SELECT estado,
    COUNT(*) AS incidencias
FROM incidencias
GROUP BY estado;

-- Incidencias por prioridad y estado (esperado: 4 filas)
SELECT prioridad, estado,
    COUNT(id_incidencia) AS incidencias
FROM incidencias
GROUP BY prioridad, estado
ORDER BY prioridad, estado;

-- Incidencias por activo: total y abiertas (esperado: 5 filas)
SELECT asset,
       COUNT(*) AS total,
       SUM(CASE WHEN estado = 'abierta' THEN 1 ELSE 0 END) AS abiertas
FROM incidencias
GROUP BY asset
ORDER BY total DESC, asset;

-- Activos con más de una incidencia (esperado: AF001 2, AF003 3)
SELECT asset, 
    COUNT(*) AS total
FROM incidencias
GROUP BY asset
HAVING COUNT(*) > 1
ORDER BY asset;

-- Incidencias por área (incidencias, activos afectados, altas) (esperado: CIO 4/3/1, IT Risk 3/1/2)
SELECT o.area,
       COUNT(*) AS incidencias,
       COUNT(DISTINCT i.asset) AS activos_afectados,
       SUM(CASE WHEN i.prioridad = 'alta' THEN 1 ELSE 0 END) AS altas
FROM incidencias AS i
INNER JOIN organizaciones AS o ON i.asset = o.asset
GROUP BY o.area
ORDER BY o.area;

-- Score medio de los activos: versión con JOIN (esperado: 91.0)
SELECT ROUND(AVG(TRY_CAST(a.score AS DOUBLE)), 2) AS media_con_join
FROM activos AS a
LEFT JOIN incidencias AS i ON a.asset = i.asset;

-- Score medio de los activos: versión sin JOIN (esperado: 90.81)
SELECT ROUND(AVG(TRY_CAST(score AS DOUBLE)), 2) AS media_real
FROM activos