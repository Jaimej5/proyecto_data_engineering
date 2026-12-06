"""
Limpieza y validación de calidad del inventario de activos.

Lee el CSV de activos, normaliza los textos, aplica las reglas de calidad
y separa los registros válidos de los rechazados (con su motivo).
"""
# ↑ Docstring del FICHERO: describe qué hace este programa.

import logging
import sys
import tomllib
from pathlib import Path

import pandas as pd


# ============================================================
# 1. CONSTANTES
# Valores que no cambian durante la ejecución. En MAYÚSCULAS por convención.
# ============================================================

RAIZ = Path(__file__).resolve().parents[1]
RUTA_CONFIG = RAIZ / "config" / "config.toml"

log = logging.getLogger("limpieza")


# ============================================================
# 2. EXCEPCIONES PROPIAS (lección 2)
# ============================================================

class PipelineError(Exception):
    """Error controlado del pipeline."""


class ConfigError(PipelineError):
    """La configuración no existe o está incompleta."""


class DataQualityError(PipelineError):
    """Los datos no tienen la estructura esperada."""


# ============================================================
# 3. LOGGING Y CONFIGURACIÓN (lecciones 1 y 3)
# ============================================================

def configurar_logging(carpeta: Path) -> None:
    """Configura el log en consola y en fichero. Se llama una sola vez."""
    # NUEVO: ahora es una FUNCIÓN. Antes estaba suelto en el fichero y se
    # ejecutaba al importarlo. Así solo se ejecuta cuando main() lo pide.
    carpeta.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(carpeta / "limpieza.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


CLAVES_OBLIGATORIAS = [
    ("general", "nivel_log"),
    ("rutas", "activos"),
    ("rutas", "salida"),
    ("reglas", "estados_validos"),
    ("reglas", "scopes_validos"),
    ("reglas", "columnas_obligatorias"),
]


def cargar_config(ruta: Path) -> dict:
    """Lee el TOML y comprueba que tiene las claves obligatorias."""
    if not ruta.exists():
        raise ConfigError(f"No existe el fichero de configuración: {ruta}")

    with ruta.open("rb") as f:
        cfg = tomllib.load(f)

    for seccion, clave in CLAVES_OBLIGATORIAS:
        if clave not in cfg.get(seccion, {}):
            raise ConfigError(f"Falta [{seccion}] {clave} en {ruta.name}")

    log.info("Configuración cargada: %s", ruta.name)
    return cfg


# ============================================================
# 4. PASOS DEL PROCESO
# Cada función: RECIBE lo que necesita → hace UN trabajo → DEVUELVE el resultado
# ============================================================

def cargar(ruta: Path, obligatorias: list[str]) -> pd.DataFrame:
    """Lee el CSV y comprueba que tiene las columnas obligatorias."""
    try:
        df = pd.read_csv(ruta)
    except FileNotFoundError as e:
        raise DataQualityError(f"No existe el fichero de entrada: {ruta}") from e

    faltan = set(obligatorias) - set(df.columns)
    if faltan:
        raise DataQualityError(f"{ruta.name}: faltan columnas {sorted(faltan)}")

    log.info("Leído %s: %d filas", ruta.name, len(df))
    return df


def limpiar(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza textos, convierte tipos y elimina duplicados."""
    df = df.copy()
    # copy() → trabajamos sobre una COPIA. La tabla original que nos pasan no se toca.

    # 1. Quitar espacios (ANTES de buscar duplicados: tu pregunta del bloque 1)
    for columna in ["asset", "status", "scope", "critical"]:
        df[columna] = df[columna].str.strip()
    df["status"] = df["status"].str.lower()
    df["scope"] = df["scope"].str.lower()

    # 2. Score a número, avisando de lo que se pierde (lección 1, tarea 1)
    nulos_antes = df["score"].isna().sum()
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    no_numericos = df["score"].isna().sum() - nulos_antes
    if no_numericos > 0:
        log.warning("Score: %d valores no numéricos convertidos a nulo", no_numericos)

    # 3. critical a booleano. Lo que no sea "Yes"/"No" queda vacío
    #    y lo rechaza la regla "critical no válido" (ya no se pierde en silencio)
    df["critical"] = df["critical"].map({"Yes": True, "No": False})

    # 4. Duplicados, contando cuántos se eliminan
    filas_antes = len(df)
    df = df.drop_duplicates()
    duplicados = filas_antes - len(df)
    if duplicados > 0:
        log.warning("Eliminadas %d filas duplicadas", duplicados)

    return df


def construir_reglas(cfg: dict) -> list:
    """Devuelve la lista de reglas de calidad: (motivo, condición que la INCUMPLE)."""
    estados = cfg["reglas"]["estados_validos"]     # ← de config.toml
    scopes = cfg["reglas"]["scopes_validos"]       # ← de config.toml

    return [
        ("asset no informado",
         lambda d: d["asset"].isna()),
        ("status no informado",
         lambda d: d["status"].isna()),
        ("status no válido",
         lambda d: d["status"].notna() & ~d["status"].isin(estados)),
        ("scope no informado",
         lambda d: d["scope"].isna()),
        ("scope no válido",
         lambda d: d["scope"].notna() & ~d["scope"].isin(scopes)),
        ("score no informado o no numérico",
         lambda d: d["score"].isna()),
        ("score fuera de rango",
         lambda d: d["score"].notna() & ~d["score"].between(0, 100)),
        ("critical no válido",
         lambda d: d["critical"].isna()),
        ("org_information no informado",
         lambda d: d["status"].isin(["production", "disuse/inactive"])
                   & (d["scope"] == "owner")
                   & d["org_information"].isna()),
    ]


def validar(df: pd.DataFrame, reglas: list) -> pd.DataFrame:
    """Aplica cada regla UNA vez y rellena error_calidad y es_valido."""
    df = df.copy()
    df["error_calidad"] = ""                     # empieza vacío para todas las filas

    for motivo, incumple in reglas:
        # En cada vuelta: motivo = "status no válido", incumple = su lambda
        filas_mal = incumple(df)                 # True en las filas que incumplen esta regla
        df.loc[filas_mal, "error_calidad"] += motivo + "; "
        if filas_mal.sum() > 0:
            log.info("Regla '%s': %d filas", motivo, filas_mal.sum())

    df["es_valido"] = df["error_calidad"].eq("")
    # Válido = no ha acumulado ningún motivo. Ya no puede contradecir a error_calidad.
    return df


def separar(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (válidos, rechazados)."""
    validos = df[df["es_valido"]].copy()
    rechazados = df[~df["es_valido"]].copy()
    return validos, rechazados
    # Una función puede devolver DOS cosas a la vez (una tupla).
    # Quien la llama las recoge así: validos, rechazados = separar(df)


def guardar(validos: pd.DataFrame, rechazados: pd.DataFrame, carpeta: Path) -> None:
    """Escribe los dos ficheros de salida."""
    carpeta.mkdir(parents=True, exist_ok=True)
    # Sufijo _v2 para poder COMPARAR con lo que generaba limpieza.py
    validos.to_csv(carpeta / "activos_limpios_v2.csv", index=False)
    rechazados.to_csv(carpeta / "errores_calidad_v2.csv", index=False)
    log.info("Ficheros escritos en %s", carpeta)


# ============================================================
# 5. MAIN: orquesta los pasos y es el ÚNICO que atrapa errores
# Se lee como un índice: qué hace el programa, en orden.
# ============================================================

def main() -> int:
    configurar_logging(RAIZ / "logs")
    log.info("=== Inicio limpieza ===")
    try:
        cfg = cargar_config(RUTA_CONFIG)
        logging.getLogger().setLevel(cfg["general"]["nivel_log"])

        df = cargar(RAIZ / cfg["rutas"]["activos"], cfg["reglas"]["columnas_obligatorias"])
        leidas = len(df)

        df = limpiar(df)
        duplicadas = leidas - len(df)
        df = validar(df, construir_reglas(cfg))
        validos, rechazados = separar(df)
        guardar(validos, rechazados, RAIZ / cfg["rutas"]["salida"])

        log.info("Resumen | leídas=%d duplicadas=%d válidas=%d rechazadas=%d",
                 leidas, duplicadas, len(validos), len(rechazados))
        log.info("=== Fin: ejecución correcta ===")
        return 0

    except PipelineError as e:
        log.error("Pipeline detenido: %s", e)
        return 1

    except Exception:
        log.exception("Error inesperado")
        return 2


if __name__ == "__main__":
    sys.exit(main())