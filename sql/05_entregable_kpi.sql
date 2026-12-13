-- Vista limpios: normaliza textos, convierte tipos y quita duplicados
CREATE OR REPLACE VIEW limpios AS
SELECT DISTINCT -- elimina filas repetidas
       TRIM(asset) AS asset,
       LOWER(TRIM(status)) AS status,
       LOWER(TRIM(scope)) AS scope, -- esta columna se normaliza = que status
       org_information,
       CASE TRIM(critical) WHEN 'Yes' THEN TRUE WHEN 'No' THEN FALSE END AS critical, -- el otro valor válido de critical como en CSV
       TRY_CAST(score AS DOUBLE) AS score, -- conversion a numero que no falla con ERROR
       TRY_CAST(fecha_alta AS DATE) AS fecha_alta -- tipo de dato para las fechas
FROM activos;
-- Comprobación de la parte 1 (esperado: 9 filas)
--SELECT * FROM limpios ORDER BY asset

-- Vista calidad: cada fila con sus motivos de rechazo
CREATE OR REPLACE VIEW calidad AS
SELECT *,
       CONCAT_WS(' | ',
           CASE WHEN asset IS NULL THEN 'asset no informado' END,
           CASE WHEN status IS NULL THEN 'status no informado' END,
           CASE WHEN status NOT IN ('production', 'development', 'disuse/inactive') THEN 'status no válido' END,
           CASE WHEN scope IS NULL THEN 'scope no informado' END,
           CASE WHEN scope NOT IN ('owner','not owner') THEN 'scope no válido' END,
           CASE WHEN score IS NULL THEN 'score no informado o no numérico' END,
           CASE WHEN score NOT BETWEEN 0 AND 100 THEN 'score fuera de rango' END,
           CASE WHEN critical IS NULL THEN 'critical no válido' END,
           CASE WHEN status IN ('production', 'disuse/inactive')
                 AND scope = 'owner'
                 AND org_information IS NULL THEN 'org_information no informado' END,
           CASE WHEN fecha_alta IS NULL THEN 'fecha de alta no válida o no informada' END
       ) AS error_calidad
FROM limpios;
-- Comprobación de la parte 2 (esperado: 9 filas, 5 con motivo)
--SELECT asset, error_calidad FROM calidad ORDER BY asset


-- Reconciliación (esperado: 10, 1, 4, 5)
--SELECT (SELECT COUNT(*) FROM activos) AS leidas,
--       (SELECT COUNT(*) FROM activos) - (SELECT COUNT(*) FROM limpios) AS duplicadas,
--       (SELECT COUNT(*) FROM calidad WHERE error_calidad = '') AS validas,
--       (SELECT COUNT(*) FROM calidad WHERE error_calidad <> '') AS rechazadas


-- Rechazos con su motivo (esperado: 5 filas)
--SELECT asset, error_calidad
--FROM rechazadas
--ORDER BY asset


-- KPI por área (esperado: CIO 2/2, IBO 1/1, IT Risk 1/1)
-- ── PASO 1: quedarse con los activos válidos ──────────────────────
-- Equivale a: validos = no rechazados (limpieza_v2.py)
WITH validos AS (
    SELECT * FROM calidad
    WHERE error_calidad = ''
),
-- ── PASO 2: añadir el área a cada activo válido ───────────────────
-- Equivale a: enriquecer(validos, orgs)   (transformacion.py)
enriquecidos AS (
    SELECT v.asset,
           v.score,
           COALESCE(o.area, '(sin área)') AS area
           -- OJO: Si un activo no tiene área, en lugar de NULL pone "(sin área)"!!!
    FROM validos AS v
    LEFT JOIN organizaciones AS o ON v.asset = o.asset
    -- OJO LEFT y no INNER: ningún activo válido debe desaparecer del KPI!!!
),
-- ── PASO 3: calcular el KPI por área ──────────────────────────────
-- Equivale a: kpi_por_area(enriquecidos, umbral)   (transformacion.py)
SELECT area,
       SUM(CASE WHEN score >= 90 THEN 1 ELSE 0 END) AS numerador,
       -- Cuántos activos del área cumplen el umbral: es tu columna cumple_score sumada.
       COUNT(*) AS denominador,
       -- Cuántos activos válidos hay en el área.
       ROUND(100.0 * numerador / denominador, 2) AS kpi
       -- El porcentaje, con 2 decimales. El 100.0 evita la división entera.
FROM enriquecidos
GROUP BY area
-- Una fila por área: es tu df.groupby("area").
ORDER BY area