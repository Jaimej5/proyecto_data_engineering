"""
Limpieza y validación de calidad del inventario de activos.

Lee el CSV de activos, normaliza los textos, aplica las reglas de calidad
y separa los registros válidos de los rechazados (con su motivo).
"""

#Ya no define excepciones, logging ni configuración: lo importa de comunes.py

import logging
import sys
from pathlib import Path

import pandas as pd

from comunes import (           # ◀ NUEVO: las piezas compartidas vienen de comunes.py
    RAIZ,
    DataQualityError,
    PipelineError,
    cargar_config,
    configurar_logging,
)
# ◀ YA NO están aquí: tomllib, RUTA_CONFIG, las 3 clases de excepciones, configurar_logging, CLAVES_OBLIGATORIAS ni cargar_config. Todo vive en comunes.py.

log = logging.getLogger("limpieza")


# ============================================================
# PASOS DEL PROCESO (sin cambios respecto a anoche)
# ============================================================

def cargar(ruta: Path, obligatorias: list[str]) -> pd.DataFrame:
    """Lee el CSV y comprueba que tiene las columnas obligatorias."""
    try:
        df = pd.read_csv(ruta)
    except FileNotFoundError as e:
        raise DataQualityError(f"No existe el fichero de entrada: {ruta}") from e
        # DataQualityError es el de comunes.py: el mismo que atrapará pipeline.py

    faltan = set(obligatorias) - set(df.columns)
    if faltan:
        raise DataQualityError(f"{ruta.name}: faltan columnas {sorted(faltan)}")

    log.info("Leído %s: %d filas", ruta.name, len(df))
    return df


def limpiar(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza textos, convierte tipos y elimina duplicados."""
    df = df.copy()

    for columna in ["asset", "status", "scope", "critical"]:# | 2.1
        df[columna] = df[columna].str.strip()               # |
    df["status"] = df["status"].str.lower()                 # |
    df["scope"] = df["scope"].str.lower()                   # |

    nulos_antes = df["score"].isna().sum()
    df["score"] = pd.to_numeric(df["score"], errors="coerce")                          # | 2.2
    no_numericos = df["score"].isna().sum() - nulos_antes                              # |
    if no_numericos > 0:                                                               # |
        log.warning("Score: %d valores no numéricos convertidos a nulo", no_numericos) # |

    df["critical"] = df["critical"].map({"Yes": True, "No": False}) # | 2.3

    fecha_nula_antes = df["fecha_alta"].isna().sum()
    df["fecha_alta"] = pd.to_datetime(df["fecha_alta"], errors="coerce")                    
    fechas_no_numericas = df["fecha_alta"].isna().sum() - fecha_nula_antes                        
    if fechas_no_numericas > 0:                                                              
        log.warning("Fecha alta: %d valores no válidos convertidos a nulo", fechas_no_numericas)


    filas_antes = len(df)                                           # | 2.4
    df = df.drop_duplicates()                                       # |
    duplicados = filas_antes - len(df)                              # |
    if duplicados > 0:                                              # |
        log.warning("Eliminadas %d filas duplicadas", duplicados)   # |

    return df


def construir_reglas(cfg: dict) -> list:
    """Devuelve la lista de reglas de calidad: (motivo, condición que la INCUMPLE).""" # LAS EVALUACIONES QUE SON SEGUIDAS Y CASI IDENTICAS, SE HACEN CON LAMBDAS QUE ES UNA MANERA MÁS CORTA # ── 1. Sacamos de la configuración las listas de valores permitidos ──
    estados = cfg["reglas"]["estados_validos"]
    scopes = cfg["reglas"]["scopes_validos"]
    
    # ── 2. Devolvemos una LISTA de reglas ──
    # Cada regla es una PAREJA (tupla) de dos cosas:
    #   ("texto del motivo",  lambda que dice QUÉ FILAS INCUMPLEN)
    #
    # ¡OJO! La lambda devuelve True en las filas que están MAL, no en las que están bien.
    # Por eso se llama "incumple".
    #
    # Aquí NO se aplica ninguna regla. Solo se ESCRIBEN las recetas.
    # Quien las aplica es validar().

    return [

        # ── REGLA 1 ──────────────────────────────────────────────
        ("asset no informado",
         lambda d: d["asset"].isna()),
        # "Una fila incumple si su asset está vacío."
        # Con tus datos: ningún asset está vacío → todo False

        # ── REGLA 2 ──────────────────────────────────────────────
        ("status no informado",
         lambda d: d["status"].isna()),
        # "Una fila incumple si su status está vacío."
        # Con tus datos: AF009 → True. El resto → False

        # ── REGLA 3 ──────────────────────────────────────────────
        ("status no válido",
         lambda d: d["status"].notna() & ~d["status"].isin(estados)),
        # "Una fila incumple si su status TIENE valor  Y  ese valor NO está en la lista."
        #
        #   d["status"].notna()          → True si el status tiene algo escrito
        #   d["status"].isin(estados)    → True si el status está en la lista de válidos
        #   ~                            → le da la vuelta: True ↔ False (= "NO está en la lista")
        #   &                            → "Y": las dos cosas a la vez
        #
        # ¿Por qué el notna()? Para no repetir motivo: si el status está VACÍO,
        # ya lo dice la regla 2. Sin el notna(), AF009 tendría dos motivos para lo mismo
        # ("no informado" y "no válido"), porque un vacío tampoco está en la lista.
        #
        # ¿Y "estados"? La lambda RECUERDA la variable "estados" de arriba,
        # aunque se ejecute más tarde dentro de validar(). Las lambdas se llevan consigo
        # las variables que había a su alrededor cuando se escribieron.
        #
        # Con tus datos: todos los status escritos son válidos → todo False

        # ── REGLA 4 ──────────────────────────────────────────────
        ("scope no informado",
         lambda d: d["scope"].isna()),
        # Igual que la regla 2, pero con scope. Con tus datos → todo False

        # ── REGLA 5 ──────────────────────────────────────────────
        ("scope no válido",
         lambda d: d["scope"].notna() & ~d["scope"].isin(scopes)),
        # Igual que la regla 3, pero con scope y su lista.
        # AF006 tiene "not owner" → SÍ está en la lista → False. Todo False.

        # ── REGLA 6 ──────────────────────────────────────────────
        ("score no informado o no numérico",
         lambda d: d["score"].isna()),
        # "Una fila incumple si su score está vacío."
        # Recuerda: limpiar() convirtió "ERROR" en vacío (NaN).
        # Con tus datos: AF004 (era "ERROR") y AF007 (vacío) → True

        # ── REGLA 7 ──────────────────────────────────────────────
        ("score fuera de rango",
         lambda d: d["score"].notna() & ~d["score"].between(0, 100)),
        # "Incumple si el score TIENE valor  Y  NO está entre 0 y 100."
        #   between(0, 100) → True si 0 <= score <= 100
        #   ~               → le da la vuelta: "fuera del rango"
        # El notna() es por lo mismo de la regla 3: los vacíos ya los cuenta la regla 6.
        # Con tus datos: todos entre 84 y 97,5 → todo False

        # ── REGLA 8 ──────────────────────────────────────────────
        ("critical no válido",
         lambda d: d["critical"].isna()),
        # limpiar() convirtió "Yes"→True y "No"→False. Cualquier otra cosa ("Si", "yes"...)
        # quedó vacía. Así que: vacío = el valor original no era válido.
        # Con tus datos: todos eran Yes/No → todo False

        # ── REGLA 9: la condicional ──────────────────────────────
        ("org_information no informado",
         lambda d: d["status"].isin(["production", "disuse/inactive"])
                   & (d["scope"] == "owner")
                   & d["org_information"].isna()),
        # "Incumple si se cumplen LAS TRES cosas a la vez:
        #    1. status es production o disuse/inactive
        #    2. Y scope es owner
        #    3. Y org_information está vacío"
        #
        # Es tu regla de negocio: org_information solo es obligatorio en ese caso.
        # Un activo en development, o uno que no es owner, puede no tenerlo.
        #
        # Los paréntesis en (d["scope"] == "owner") son OBLIGATORIOS:
        # sin ellos, Python haría primero el & y luego el ==, y daría error.
        #
        # Con tus datos:
        #   AF003 → production ✓ owner ✓ vacío ✓ → True
        #   AF007 → production ✓ owner ✓ vacío ✓ → True
        #   resto → falla al menos una de las tres → False
        ("fecha de alta no válida o no informada",
         lambda d: d["fecha_alta"].isna()),
    ]


def validar(df: pd.DataFrame, reglas: list) -> pd.DataFrame:
    """Aplica cada regla UNA vez y rellena error_calidad y es_valido."""

    df = df.copy()
    # Trabajamos sobre una COPIA. La tabla que nos pasan no se toca.

    df["error_calidad"] = ""
    # Creamos una columna nueva, vacía ("") para TODAS las filas.

    for motivo, incumple in reglas:
        # Recorremos la lista de reglas, UNA POR VUELTA.
        # Cada regla es una pareja → la desempaquetamos en dos variables:
        #   motivo   = el texto       → "score no informado o no numérico"
        #   incumple = la lambda      → lambda d: d["score"].isna()

        filas_mal = incumple(df)
        # AQUÍ se ejecuta la receta: le pasamos la tabla a la lambda.
        # Devuelve la MÁSCARA: True en las filas que incumplen.
        # En la vuelta de la regla 6:
        #   AF004 True, AF007 True, resto False

        df.loc[filas_mal, "error_calidad"] += motivo + "; "
        # df.loc[QUÉ FILAS, QUÉ COLUMNA]
        #   QUÉ FILAS   → filas_mal: solo las que tienen True
        #   QUÉ COLUMNA → "error_calidad"
        # += motivo + "; " → AÑADE el texto al final de lo que ya tenía
        #
        # Es "+=" y no "=" a propósito: si una fila incumple VARIAS reglas,
        # se ACUMULAN los motivos en lugar de sobrescribirse.

        if filas_mal.sum() > 0:
            log.info("Regla '%s': %d filas", motivo, filas_mal.sum())
            # filas_mal.sum() cuenta los True (True vale 1 y False vale 0).
            # Solo se registran las reglas que han pillado alguna fila.

    df["es_valido"] = df["error_calidad"].eq("")
    # Después de TODAS las reglas:
    #   .eq("") → True si error_calidad sigue vacío (no ha incumplido nada)
    #           → False si tiene algún motivo
    #
    # es_valido se CALCULA a partir de error_calidad.
    # Así es imposible que se contradigan.

    return df


def separar(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (válidos, rechazados)."""
    validos = df[df["es_valido"]].copy()
    rechazados = df[~df["es_valido"]].copy()
    return validos, rechazados


def guardar(validos: pd.DataFrame, rechazados: pd.DataFrame, carpeta: Path) -> None:
    """Escribe los dos ficheros de salida."""
    carpeta.mkdir(parents=True, exist_ok=True)
    validos.to_csv(carpeta / "activos_limpios_v2.csv", index=False)
    rechazados.to_csv(carpeta / "errores_calidad_v2.csv", index=False)
    log.info("Ficheros escritos en %s", carpeta)


# ============================================================
# MAIN: orquesta los pasos y es el único que atrapa errores
# ============================================================

def main() -> int:
    configurar_logging("limpieza.log")      # ◀ CAMBIA: solo el nombre del fichero de log - PASO 0
    log.info("=== Inicio limpieza ===")
    try:
        cfg = cargar_config()               # ◀ CAMBIA: sin argumentos, usa la ruta por defecto - BORRADA la línea del setLevel: ahora lo hace cargar_config por dentro - PASO 0

        df = cargar(RAIZ / cfg["rutas"]["activos"], cfg["reglas"]["columnas_obligatorias"]) # | PASO 1
        leidas = len(df)                                                                    # |

        df = limpiar(df) # PASO 2
        duplicadas = leidas - len(df)
        df = validar(df, construir_reglas(cfg)) # PASO 3    
        validos, rechazados = separar(df)   # PASO 4
        guardar(validos, rechazados, RAIZ / cfg["rutas"]["salida"]) # PASO 5

        log.info("Resumen | leídas=%d duplicadas=%d válidas=%d rechazadas=%d",  # | PASO 6
                 leidas, duplicadas, len(validos), len(rechazados))             # |
        log.info("=== Fin: ejecución correcta ===")                             # |
        return 0

    except PipelineError as e:              # el PipelineError de comunes.py
        log.error("Pipeline detenido: %s", e)
        return 1

    except Exception:
        log.exception("Error inesperado")
        return 2


if __name__ == "__main__":
    sys.exit(main())