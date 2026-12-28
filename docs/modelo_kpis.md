# Modelo de KPIs: inventario de activos

## 1. Objetivo
Definir los indicadores de calidad del inventario y de sus incidencias, cómo se calcula
cada uno y de qué tablas del modelo lógico (`docs/modelo_logico.md`) se obtienen.

## 2. Parámetros
| Parámetro | Valor | Origen |
|---|---|---|
| umbral_score | 90 | config/config.toml |

## 3. Catálogo de KPIs

### K1. % activos que cumplen calidad
| Campo | Definición |
|---|---|
| Pregunta de negocio | ¿Qué parte del inventario tiene buena calidad? |
| Numerador | Nº de activos con score ≥ umbral_score |
| Denominador | Nº de activos |
| Fórmula | Numerador / Denominador × 100 |
| Tabla de hechos | fact_inventario |
| Grano de cálculo | Carga mensual (fecha_sk) |
| Dimensiones de análisis | Área, país, criticidad |
| Filtros | status = production |
| Tipo de medida | No aditiva |
| Semáforo | 🟢 ≥ 80 % · 🟡 60-80 % · 🔴 < 60 % |
| Periodicidad | Mensual |

### K2. Activos críticos bajo umbral
| Campo | Definición |
|---|---|
| Pregunta de negocio | ¿Cuántos activos críticos tienen la calidad por debajo del umbral? |
| Fórmula | Nº de activos con critical = true y score < umbral_score |
| Tabla de hechos | fact_inventario |
| Grano de cálculo | Carga mensual (fecha_sk) |
| Dimensiones de análisis | Área, país |
| Filtros | status = production |
| Tipo de medida | Semiaditiva |
| Semáforo | 🟢 0 · 🟡 1-2 · 🔴 3 o más |
| Periodicidad | Mensual |

### K3. Score medio
| Campo | Definición |
|---|---|
| Pregunta de negocio | ¿Cuál es la calidad media del inventario? |
| Fórmula | Media del score |
| Tabla de hechos | fact_inventario |
| Grano de cálculo | Carga mensual (fecha_sk) |
| Dimensiones de análisis | Área, país, criticidad |
| Filtros | status = production |
| Tipo de medida | No aditiva |
| Semáforo | 🟢 ≥ 90 · 🟡 80-90 · 🔴 < 80 |
| Periodicidad | Mensual |

### K4. Incidencias abiertas
| Campo | Definición |
|---|---|
| Pregunta de negocio | ¿Cuántas incidencias siguen sin resolver? |
| Fórmula | Nº de incidencias con estado = abierta |
| Tabla de hechos | fact_incidencias |
| Grano de cálculo | Situación en la fecha de la carga de datos (sin fecha de incidencia) |
| Dimensiones de análisis | Área, país, prioridad |
| Filtros | — |
| Tipo de medida | Aditiva |
| Semáforo | 🟢 ≤ 2 · 🟡 3-5 · 🔴 más de 5 |
| Periodicidad | Mensual |

### K5. % incidencias abiertas de prioridad alta
| Campo | Definición |
|---|---|
| Pregunta de negocio | De lo que está sin resolver, ¿qué parte es urgente? |
| Numerador | Nº de incidencias con estado = abierta y prioridad = alta |
| Denominador | Nº de incidencias con estado = abierta |
| Fórmula | Numerador / Denominador × 100 |
| Tabla de hechos | fact_incidencias |
| Grano de cálculo | Situación en la fecha de la carga de datos (sin fecha de incidencia) |
| Dimensiones de análisis | Área, país |
| Filtros | — |
| Tipo de medida | No aditiva |
| Semáforo | 🟢 < 25 % · 🟡 25-50 % · 🔴 > 50 % |
| Periodicidad | Mensual |

## 4. Matriz KPI × dimensión
| KPI | Mes | Área | País | Criticidad | Prioridad |
|---|---|---|---|---|---|
| K1. % activos que cumplen calidad | ✅ | ✅ | ✅ | ✅ | — |
| K2. Activos críticos bajo umbral | ✅ | ✅ | ✅ | — | — |
| K3. Score medio | ✅ | ✅ | ✅ | ✅ | — |
| K4. Incidencias abiertas | — | ✅ | ✅ | — | ✅ |
| K5. % incidencias abiertas de prioridad alta | — | ✅ | ✅ | — | — |

## 5. Cómo agregar cada KPI
| KPI | Tipo | Al juntar áreas, países… | Al juntar meses |
|---|---|---|---|
| K1 | No aditiva | Recalcular: suma de numeradores / suma de denominadores | Recalcular igual; nunca promediar los % de cada mes |
| K2 | Semiaditiva | se suma | Tomar el valor del ultimo mes |
| K3 | No aditiva | Recalcular: suma de scores / nº de activos | Recalcular desde numerador y denominador |
| K4 | Aditiva | se suma | No aplica (sin fecha). Si se guardara una foto mensual, tomar el último mes |
| K5 | No aditiva | se recalcula desde el numerador y denominador | No aplica (sin fecha) |

## 6. Cambios en el modelo lógico y limitaciones

**Cambios en el modelo lógico:**
- No se necesitan tablas nuevas: todos los KPIs se calculan con las tablas de `docs/modelo_logico.md`.
- Mejora propuesta: añadir a `fact_inventario` la columna `cumple_umbral` (BOOLEAN), true si score ≥ umbral_score.
  Simplifica el cálculo de K1 y K2.
- El filtro `status = production` usa el status de la versión del activo en cada carga
  (`dim_activo` es SCD tipo 2), no el status actual.

**Limitaciones:**
- K4 y K5 no tienen evolución mensual: `incidencias.csv` no tiene fecha. Pendiente: pedir
  `fecha_apertura` al sistema de origen.
- Los umbrales de los semáforos son una propuesta: pendiente de validar con negocio.
- K2 depende de que `critical` llegue como yes/no. Cualquier otro valor debe tratarse como
  error de calidad en la carga (rechazo con motivo).