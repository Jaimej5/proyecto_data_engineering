"""
Pipeline de activos: entregable de la semana 3.

extract   → lee activos y organizaciones
clean     → normaliza, convierte tipos y elimina duplicados
validate  → aplica las reglas de calidad y separa válidos / rechazados
transform → añade el área y calcula el KPI por área
load      → escribe las salidas
reconcile → comprueba que todo lo que entra sale por algún sitio
"""

import logging
import sys
from pathlib import Path

import pandas as pd

# ── Importamos de NUESTROS ficheros ──
from comunes import RAIZ, DataQualityError, PipelineError, cargar_config, configurar_logging
from limpieza_v2 import cargar, construir_reglas, limpiar, separar, validar
from transformacion import avisar_referencias_huerfanas, enriquecer, kpi_por_area
# Al importar limpieza_v2 y transformacion, sus bloques "if __name__ == '__main__'"
# NO se ejecutan: solo traemos las funciones. Para eso los pusimos.

log = logging.getLogger("pipeline")


# ============================================================
# LOAD: escribir las salidas
# ============================================================

def guardar_salidas(salidas: dict[str, pd.DataFrame], carpeta: Path) -> None:
    """Escribe cada DataFrame en CSV y todos juntos en un Excel con una hoja por salida."""
    # salidas es un DICCIONARIO: nombre → tabla. Por ejemplo:
    #   {"kpi_area": tabla_de_kpis, "errores_calidad": tabla_de_rechazados, ...}
    # Ventaja: para añadir una salida nueva, se añade al diccionario y esta función no se toca.
    # Es la misma idea que la lista de reglas.

    carpeta.mkdir(parents=True, exist_ok=True)

    for nombre, df in salidas.items():
        df.to_csv(carpeta / f"{nombre}.csv", index=False)
        # Un CSV por salida: kpi_area.csv, errores_calidad.csv...

    with pd.ExcelWriter(carpeta / "resultado_pipeline.xlsx", engine="openpyxl") as writer:
        for nombre, df in salidas.items():
            df.to_excel(writer, sheet_name=nombre[:31], index=False)
            # Una hoja por salida, dentro del mismo Excel.
            # nombre[:31] → Excel no admite nombres de hoja de más de 31 caracteres.
            #               [:31] corta el texto a los 31 primeros por si acaso.

    log.info("Salidas escritas en %s: %s", carpeta, list(salidas))


# ============================================================
# RECONCILE: todo lo que entra sale por algún sitio
# ============================================================

def reconciliar(leidas: int, duplicadas: int, validas: int, rechazadas: int) -> None:
    """Todo lo que entra tiene que salir por algún sitio."""
    if leidas != duplicadas + validas + rechazadas:
        raise DataQualityError(
            f"No cuadra: leídas={leidas} ≠ duplicadas={duplicadas} "
            f"+ válidas={validas} + rechazadas={rechazadas}"
        )
        # Tu ejercicio de anoche, convertido en CONTROL: si no cuadra,
        # el pipeline no da el resultado por bueno.

    log.info("Resumen | leídas=%d duplicadas=%d válidas=%d rechazadas=%d",
             leidas, duplicadas, validas, rechazadas)


# ============================================================
# MAIN: orquesta las 6 etapas y es el ÚNICO que atrapa errores
# ============================================================

def main() -> int:
    configurar_logging("pipeline.log")
    log.info("=== Inicio pipeline ===")
    try:
        cfg = cargar_config()
        reglas_cfg = cfg["reglas"]
        # Atajo: en lugar de escribir cfg["reglas"][...] todo el rato, reglas_cfg[...]

        # ── 1. EXTRACT ──
        activos = cargar(RAIZ / cfg["rutas"]["activos"], reglas_cfg["columnas_obligatorias"])
        orgs = cargar(RAIZ / cfg["rutas"]["organizaciones"], reglas_cfg["columnas_organizaciones"])
        # La MISMA función cargar() sirve para los dos CSV: cada uno con sus columnas obligatorias
        leidas = len(activos)

        # ── 2. CLEAN ──
        activos = limpiar(activos)
        duplicadas = leidas - len(activos)

        # ── 3. VALIDATE ──
        activos = validar(activos, construir_reglas(cfg))
        validos, rechazados = separar(activos)
        avisar_referencias_huerfanas(orgs, activos)

        # ── 4. TRANSFORM ──
        enriquecidos = enriquecer(validos, orgs)
        kpis = kpi_por_area(enriquecidos, reglas_cfg["umbral_score"])

        for fila in kpis.itertuples():
            # itertuples() → recorre la tabla fila a fila.
            # Cada fila se usa como fila.area, fila.numerador, fila.denominador, fila.kpi
            log.info("KPI %-12s %d/%d = %s%%", fila.area, fila.numerador, fila.denominador, fila.kpi)
            # %-12s → el área ocupa 12 caracteres, para que los KPI salgan alineados
            # %s en el kpi (y no %.2f) → porque puede ser None si el denominador fuera 0
            # %% → el símbolo % literal

        # ── 5. LOAD ──
        guardar_salidas(
            {
                "activos_enriquecidos": enriquecidos,
                "errores_calidad": rechazados,
                "kpi_area": kpis,
            },
            RAIZ / cfg["rutas"]["salida"],
        )

        # ── 6. RECONCILE ──
        reconciliar(leidas, duplicadas, len(validos), len(rechazados))

        log.info("=== Fin: ejecución correcta ===")
        return 0

    except PipelineError as e:
        # Atrapa ConfigError (de comunes) y DataQualityError (de limpieza_v2,
        # transformacion o de aquí), porque TODOS son la misma clase de comunes.py
        log.error("Pipeline detenido: %s", e)
        return 1

    except Exception:
        log.exception("Error inesperado")
        return 2


if __name__ == "__main__":
    sys.exit(main())