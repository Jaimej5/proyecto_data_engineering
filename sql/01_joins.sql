-- Cuántas filas tiene cada tabla (esperado: activos 10, organizaciones 7)
-- UNION ALL pone el resultado de la segunda consulta debajo del de la primera.
SELECT 'activos' AS tabla, COUNT(*) AS filas FROM activos
UNION ALL
SELECT 'organizaciones', COUNT(*) FROM organizaciones;

-- activos que tienen área (esperado: los 6 asset de organizaciones que tienen assset) A y B que tengan una columna de B
-- La columna común a las dos tablas es asset: es el puente para unirlas.
-- INNER → solo se quedan los activos que han encontrado esa fila (6 de 10).
-- No salen AF004, AF007 ni AF009 (no tienen fila en organizaciones)
-- ni AF999 (está en organizaciones, pero no en activos).
SELECT a.asset, a.status, o.area
FROM activos AS a
INNER JOIN organizaciones AS o ON a.asset = o.asset
ORDER BY a.asset;

-- LEFT JOIN: todos los activos, tengan área o no (esperado: 10 activos unicos tengan asset o no) A o B
-- LEFT JOIN conserva TODAS las filas de la tabla del FROM (activos), tal como vienen.
SELECT a.asset, a.status, o.area
FROM activos AS a
LEFT JOIN organizaciones AS o ON a.asset = o.asset
ORDER BY a.asset;

-- Anti-join: activos SIN área (esperado: 4) A y B que no tengan una columna de B
-- Paso 1: LEFT JOIN → conservo todos los activos.
-- Paso 2: WHERE o.asset IS NULL → me quedo solo con los que NO encontraron pareja.
SELECT a.asset
FROM activos AS a
LEFT JOIN organizaciones AS o ON a.asset = o.asset
WHERE o.asset IS NULL;

-- Organizaciones huérfanas: assets de organizaciones que NO existen en activos (esperado: 1) B (tablas al reves)
-- Es el anti-join anterior con las tablas cambiadas de sitio.
-- Paso 1: LEFT JOIN desde organizaciones → conservo todas las organizaciones.
-- Paso 2: WHERE a.asset IS NULL → me quedo con las que NO encontraron activo.
SELECT o.asset, o.area
FROM organizaciones AS o
LEFT JOIN activos AS a ON o.asset = a.asset
WHERE a.asset IS NULL