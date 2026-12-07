"""
Piezas compartidas por todos los programas del proyecto:
rutas, excepciones propias, logging y configuración.
"""
# las excepciones existen en un solo sitio y todos los ficheros las importan de ahí. Siempre son la misma clase.
import logging
import tomllib #importa de tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RUTA_CONFIG = RAIZ / "config" / "config.toml"

log = logging.getLogger("comunes")


# ============================================================
# EXCEPCIONES PROPIAS: definidas UNA sola vez para todo el proyecto
# ============================================================

class PipelineError(Exception):
    """Error controlado del pipeline."""


class ConfigError(PipelineError):
    """La configuración no existe, está incompleta o mal escrita."""


class DataQualityError(PipelineError):
    """Los datos no tienen la estructura esperada."""


# ============================================================
# LOGGING
# ============================================================

def configurar_logging(nombre_fichero: str) -> None:
    """Configura el log en consola y en logs/<nombre_fichero>. Se llama una sola vez."""
    # ◀ Recibe solo el NOMBRE del fichero de log: cada programa escribe en el suyo (pipeline.log, limpieza.log...) pero todos con el mismo formato
    carpeta = RAIZ / "logs"
    carpeta.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)-14s | %(message)s",
        # ◀ %(name)-14s: el nombre del logger ocupa 14 caracteres. Ahora habrá varios (pipeline, limpieza, transformacion...) y así las columnas quedan alineadas
        handlers=[
            logging.FileHandler(carpeta / nombre_fichero, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


# ============================================================
# CONFIGURACIÓN
# ============================================================

CLAVES_OBLIGATORIAS = [
    ("general", "nivel_log"),
    ("rutas", "activos"),
    ("rutas", "organizaciones"),
    ("rutas", "salida"),
    ("reglas", "estados_validos"),
    ("reglas", "scopes_validos"),
    ("reglas", "columnas_obligatorias"),
    ("reglas", "columnas_organizaciones"),
    ("reglas", "umbral_score"),
]


def cargar_config(ruta: Path = RUTA_CONFIG) -> dict:
    # ◀ "ruta: Path = RUTA_CONFIG" → si no le pasas ruta, usa la de por defecto. Igual que el mode="a" de FileHandler: cargar_config() sin nada ya funciona.
    """Lee el TOML y comprueba que tiene las claves obligatorias."""
    if not ruta.exists():
        raise ConfigError(f"No existe el fichero de configuración: {ruta}")

    try:
        with ruta.open("rb") as f:
            cfg = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        # Lo que aprendiste anoche con el "90s"
        raise ConfigError(f"{ruta.name} tiene un error de formato: {e}") from e

    for seccion, clave in CLAVES_OBLIGATORIAS:
        if clave not in cfg.get(seccion, {}):
            raise ConfigError(f"Falta [{seccion}] {clave} en {ruta.name}")

    logging.getLogger().setLevel(cfg["general"]["nivel_log"])
    log.info("Configuración cargada: %s", ruta.name)
    return cfg