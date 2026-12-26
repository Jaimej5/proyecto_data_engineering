# Modelo lógico: inventario de activos

## 1. Objetivo
Modelo dimensional en esquema estrella para analizar el inventario de activos
y sus incidencias: evolución del score por carga mensual, estado de cada activo
en cualquier fecha (SCD tipo 2) e incidencias por activo, área y país.

## 2. Fuentes
| Fichero | Columnas | Se usa en |
|---|---|---|
| activos_sucios.csv | asset, status, scope, org_information, critical, score, fecha_alta | dim_activo |
| organizaciones.csv | asset, area, pais | dim_activo |
| inventario_historico.csv | asset, status, score, fecha_carga | dim_activo, fact_inventario |
| incidencias.csv | id_incidencia, asset, prioridad, estado | fact_incidencias |

## 3. Tablas y grano
| Tabla | Tipo | Grano (una fila por…) |
|---|---|---|
| dim_activo | Dimensión (SCD 2) | versión de cada activo |
| dim_fecha | Dimensión | día del calendario |
| fact_inventario | Hechos | activo y carga mensual |
| fact_incidencias | Hechos | incidencia |

## 4. Definición de columnas

### dim_activo
| Columna | Tipo | Clave | Descripción | Origen |
|---|---|---|---|---|
| activo_sk | INTEGER | PK | Clave subrogada; -1 = activo desconocido | Generada |
| asset | VARCHAR | — | Código del activo (clave natural) | activos_sucios.csv |
| status | VARCHAR | — | Estado del activo en esa versión | inventario_historico.csv |
| scope | VARCHAR | — | Ámbito del activo | activos_sucios.csv |
| critical | BOOLEAN | — | Si el activo es crítico | activos_sucios.csv |
| fecha_alta | DATE | — | Fecha de alta del activo | activos_sucios.csv |
| area | VARCHAR | — | Área a la que pertenece | organizaciones.csv|
| pais | VARCHAR | — | País | organizaciones.csv |
| valido_desde | DATE | — | Inicio de la versión | Calculada (SCD 2) |
| valido_hasta | DATE | — | Fin de la versión; NULL si es la vigente | Calculada (SCD 2) |
| es_actual | BOOLEAN | — | true si es la versión vigente | Calculada (SCD 2) |

### dim_fecha
| Columna | Tipo | Clave | Descripción | Origen |
|---|---|---|---|---|
| fecha_sk | INTEGER | PK | Fecha en formato AAAAMMDD | Generada |
| fecha | DATE | — | Fecha del día | Generada |
| anio | INTEGER | — | Año | Generada |
| mes | INTEGER | — | Mes (1-12) | Generada |
| nombre_mes | VARCHAR | — | Nombre del mes | Generada |
| trimestre | INTEGER | — | Trimestre (1-4) | Generada |

### fact_inventario
| Columna | Tipo | Clave | Descripción | Origen |
|---|---|---|---|---|
| activo_sk | INTEGER | PK, FK → dim_activo | Versión del activo en esa carga | dim_activo |
| fecha_sk | INTEGER | PK, FK → dim_fecha | Fecha de la carga | inventario_historico.csv (fecha_carga) |
| score | DOUBLE | — | Score medido en la carga | inventario_historico.csv |

### fact_incidencias
| Columna | Tipo | Clave | Descripción | Origen |
|---|---|---|---|---|
| id_incidencia | VARCHAR | PK | Identificador de la incidencia (dimensión degenerada) | incidencias.csv |
| activo_sk | INTEGER | FK → dim_activo | Activo afectado | dim_activo |
| prioridad | VARCHAR | — | Prioridad de la incidencia | incidencias.csv |
| estado | VARCHAR | — | Estado de la incidencia | incidencias.csv |

> Decisiones: `fecha_sk` usa el formato AAAAMMDD. `org_information` no se usa; el área se toma de organizaciones.csv.

## 5. Diagrama

```mermaid
erDiagram
    dim_activo ||--o{ fact_inventario : "activo_sk"
    dim_fecha ||--o{ fact_inventario : "fecha_sk"
    dim_activo ||--o{ fact_incidencias : "activo_sk"
```

## 6. Preguntas que responde y limitaciones

**Preguntas que responde:**
- Evolución del score medio por mes, área o país (fact_inventario + dim_fecha + dim_activo).
- Estado de cada activo en cualquier fecha (dim_activo, SCD 2).
- Número de incidencias por activo , área, país, prioridad y estado (fact_incidencias + dim_activo).

**Limitaciones y pendientes:**
- incidencias.csv no tiene fecha: fact_incidencias no se une con dim_fecha y no se pueden
  analizar incidencias por mes. Pendiente: pedir `fecha_apertura` al sistema de origen.
- `critical` viene como texto (yes/no): se convierte a BOOLEAN al cargar.
- Los registros cuyo asset no existe en el inventario (por ejemplo, AF999 en organizaciones.csv)
  se asignan a `activo_sk = -1` (activo desconocido) en lugar de perderse.