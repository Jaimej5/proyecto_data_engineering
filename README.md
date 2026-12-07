# Pipeline de calidad de inventario de activos

Pipeline en Python que lee un inventario de activos tecnológicos, valida su calidad,
lo enriquece con el área responsable y calcula un KPI de cumplimiento por área.

Datos sintéticos, creados para este proyecto.

## Qué hace

| Etapa | Qué hace |
|---|---|
| Extract | Lee activos y organizaciones y comprueba sus columnas obligatorias |
| Clean | Normaliza textos, convierte tipos y elimina duplicados |
| Validate | Aplica 9 reglas de calidad; cada rechazo queda registrado con su motivo |
| Transform | Merge validado con organizaciones y KPI por área (score >= umbral) |
| Load | Escribe CSV y un Excel con una hoja por salida |
| Reconcile | Comprueba que leídas = duplicadas + válidas + rechazadas |

## Diseño

- **Configuración externa** (`config/config.toml`): rutas, valores válidos y umbral, sin tocar el código.
- **Reglas de calidad definidas una sola vez** como lista de (motivo, condición).
- **Tres tipos de problema**: estructural (detiene el pipeline), de registro (va a rechazos) y aviso (warning).
- **Errores controlados**: jerarquía propia (`PipelineError`), códigos de salida 0 / 1 / 2.
- **Logging** con métricas de calidad en `logs/pipeline.log`.
- **20 tests** con pytest.

## Ejecución

```
launcher.bat
```
o manualmente:
```
python -m pytest -v
python src/pipeline.py
```

## Estructura

```
config/config.toml        configuración
src/comunes.py            excepciones, logging y carga de configuración
src/limpieza_v2.py        extract, clean, validate
src/transformacion.py     merge y KPI por área
src/calculos.py           cálculo de KPIs
src/pipeline.py           orquestador
tests/                    tests con pytest
```