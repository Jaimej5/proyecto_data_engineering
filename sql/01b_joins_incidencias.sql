-- Total de incidencias (esperado: 8)
SELECT COUNT(*) AS incidencias FROM incidencias;

-- Incidencias con el status de su activo (esperado: 8)
SELECT i.id_incidencia, i.asset, a.status
FROM incidencias AS i
LEFT JOIN activos AS a ON i.asset = a.asset
ORDER BY i.id_incidencia;

-- activos sin incidencia (esperado: 6)
SELECT a.asset, i.id_incidencia
FROM activos AS a
LEFT JOIN incidencias AS i ON i.asset = a.asset
WHERE i.id_incidencia IS NULL
ORDER BY a.asset;

-- incidencias que no tienen activo en activos (esperado: 1)
SELECT i.id_incidencia, i.asset
FROM incidencias AS i
LEFT JOIN activos AS a ON i.asset = a.asset
WHERE a.asset IS NULL;

-- incidencias abiertas con el área de su activo (esperado: 4)
SELECT i.id_incidencia, o.area
FROM incidencias AS i
LEFT JOIN organizaciones AS o ON i.asset = o.asset
WHERE (i.estado)='abierta' AND o.area IS NOT NULL;

-- Activos con sus incidencias: ¿cuántas filas?
SELECT COUNT(*) AS filas
FROM activos AS a
LEFT JOIN incidencias AS i ON a.asset = i.asset;
