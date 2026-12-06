import logging
import sys
import tomllib                      # ◀ NUEVO: lector de TOML (viene con Python, no hay que instalarlo)
from pathlib import Path

import pandas as pd


# ============================================================
# EXCEPCIONES PROPIAS
# ============================================================

class PipelineError(Exception):
    """Error controlado del pipeline."""


class ConfigError(PipelineError):   # ◀ NUEVO: otro miembro de la familia PipelineError
    """La configuración no existe o está incompleta."""


# ============================================================
# RUTAS Y LOGGING
# ============================================================

RAIZ = Path(__file__).resolve().parents[1]
RUTA_CONFIG = RAIZ / "config" / "config.toml"     # ◀ NUEVO
CARPETA_LOGS = RAIZ / "logs"
CARPETA_LOGS.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(CARPETA_LOGS / "config.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("config")


# ============================================================
# CARGA DE LA CONFIGURACIÓN                       ◀ NUEVO
# ============================================================

# Pares (sección, clave) que el programa NECESITA para funcionar
CLAVES_OBLIGATORIAS = [
    ("general", "nivel_log"),
    ("rutas", "activos"),
    ("reglas", "estados_validos"),
    ("reglas", "umbral_score"),
]


def cargar_config(ruta: Path) -> dict:
    """Lee el fichero TOML y comprueba que tiene las claves obligatorias."""

    # 1. ¿Existe el fichero?
    if not ruta.exists():
        raise ConfigError(f"No existe el fichero de configuración: {ruta}")

    # 2. Leerlo
    with ruta.open("rb") as f:
        # "rb" = read binary. tomllib exige abrir el fichero en modo binario.
        # "with" abre el fichero y lo cierra solo al terminar el bloque.
        cfg = tomllib.load(f)
        # cfg es ahora un diccionario: cfg["reglas"]["umbral_score"] → 90

    # 3. ¿Tiene todo lo necesario?
    for seccion, clave in CLAVES_OBLIGATORIAS:
        if clave not in cfg.get(seccion, {}):
            # cfg.get(seccion, {}) → la sección; si no existe, un diccionario vacío
            # (así no falla con KeyError si falta la sección entera)
            raise ConfigError(f"Falta [{seccion}] {clave} en {ruta.name}")

    log.info("Configuración cargada: %s", ruta.name)
    return cfg


# ============================================================
# MAIN
# ============================================================

def main() -> int:
    log.info("Inicio")
    try:
        cfg = cargar_config(RUTA_CONFIG)

        logging.getLogger().setLevel(cfg["general"]["nivel_log"])
        # ◀ NUEVO: el nivel del log sale de la configuración.
        # Cambiar a DEBUG ya no exige tocar el .py (respuesta a la pregunta de la lección 1)
        log.debug("Secciones de configuración: %s", list(cfg))

        # Ruta del CSV: sale de la configuración
        ruta_activos = RAIZ / cfg["rutas"]["activos"]
        df = pd.read_csv(ruta_activos)
        log.info("Leído %s: %d filas", ruta_activos.name, len(df))

        # Estados válidos: salen de la configuración
        estados = df["status"].str.strip().str.lower()
        invalidos = (~estados.isin(cfg["reglas"]["estados_validos"])).sum()
        log.info("Status no válidos: %d", invalidos)

        # Umbral: sale de la configuración
        umbral = cfg["reglas"]["umbral_score"]
        score = pd.to_numeric(df["score"], errors="coerce")
        cumplen = (score >= umbral).sum()
        log.info("Activos con score >= %d: %d", umbral, cumplen)

        log.info("Fin: ejecución correcta")
        return 0

    except PipelineError as e:
        # Atrapa ConfigError y DataQualityError: los dos son de la familia PipelineError
        log.error("Pipeline detenido: %s", e)
        return 1

    except Exception:
        log.exception("Error inesperado")
        return 2


if __name__ == "__main__":
    sys.exit(main())