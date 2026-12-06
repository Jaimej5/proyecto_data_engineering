# ════════════════════════════════════════════════════════════
# IMPORTS
# ════════════════════════════════════════════════════════════

import logging          # para escribir el log
import sys              # NUEVO: para devolver el código de salida al terminar (sys.exit)
from pathlib import Path   # para construir rutas

import pandas as pd     # para leer el CSV como tabla


# ════════════════════════════════════════════════════════════
# EXCEPCIONES PROPIAS
# Creamos NUESTROS PROPIOS tipos de error, igual que existen FileNotFoundError o KeyError, pero con nombres que significan algo para nuestro pipeline. FIJATE EN LA JERARQUIA
# ════════════════════════════════════════════════════════════

class PipelineError(Exception):
    """Error controlado del pipeline."""
# "class PipelineError(Exception)" = crea un tipo de error nuevo llamado PipelineError, que ES un tipo de Exception (la base de todos los errores).
# No necesita código dentro: solo queremos que tenga un NOMBRE propio.
# La línea """...""" es una descripción (ver duda 3 más abajo).

class DataQualityError(PipelineError):
    """Los datos no tienen la estructura esperada."""
# DataQualityError ES un tipo de PipelineError.
# Familia:  Exception  →  PipelineError  →  DataQualityError
# Por eso, un "except PipelineError" atrapa también los DataQualityError

# ════════════════════════════════════════════════════════════
# CONFIGURACIÓN DEL LOGGING (igual que en la lección 1)
# ════════════════════════════════════════════════════════════

RAIZ = Path(__file__).resolve().parents[1]
CARPETA_LOGS = RAIZ / "logs"
CARPETA_LOGS.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(CARPETA_LOGS / "excepciones.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

log = logging.getLogger("excepciones")
# LÍNEA 37 → ver duda 1 más abajo.


# ════════════════════════════════════════════════════════════
# FUNCIONES
# Regla: las funciones LANZAN errores (raise) cuando detectan un
# problema, pero NO los atrapan. Atrapar es trabajo de main().
# ════════════════════════════════════════════════════════════

def leer_csv(ruta: Path) -> pd.DataFrame:
# def leer_csv(...)       → define una función llamada leer_csv
# ruta: Path               → recibe un dato llamado "ruta", que debe ser una ruta (Path)
# -> pd.DataFrame          → devuelve una tabla (DataFrame)
# ": Path" y "-> pd.DataFrame" son solo ETIQUETAS informativas (type hints):
# Python no las comprueba, pero quien lee sabe qué entra y qué sale.
    """Lee un CSV. Si no existe, lanza DataQualityError con un mensaje claro."""

    try:
        df = pd.read_csv(ruta)
        # Intenta leer el CSV. Si el fichero no existe, pandas lanza FileNotFoundError.

    except FileNotFoundError as e:
        # Si pandas lanzó FileNotFoundError, lo atrapamos aquí.
        # "as e" → guarda ese error en una variable llamada "e".

        raise DataQualityError(f"No existe el fichero de entrada: {ruta}") from e
        # Lanzamos NUESTRO error en su lugar, con un mensaje claro.
        # "from e" → guarda dentro el error original de pandas, por si alguien
        #            necesita ver el detalle técnico.
        # Traducción: "pandas me dice FileNotFoundError; yo lo convierto en un
        #             DataQualityError que dice qué fichero falta".

    log.info("Leído %s: %d filas", ruta.name, len(df))
    # Solo se llega aquí si la lectura funcionó.
    # ruta.name → solo el nombre del fichero ("activos_sucios.csv"), sin la ruta entera.

    log.debug("Columnas: %s", list(df.columns))
    # Detalle: solo aparece si el nivel es DEBUG.

    return df
    # Devuelve la tabla a quien llamó a la función.


def comprobar_columnas(df: pd.DataFrame, obligatorias: list[str]) -> None:
# Recibe:  df            → la tabla
#          obligatorias  → una lista de textos (list[str]) con los nombres de columna necesarios
# Devuelve: None         → nada. Su trabajo es comprobar, y si algo falla, lanza un error.
    """Lanza DataQualityError si falta alguna columna obligatoria."""

    faltan = set(obligatorias) - set(df.columns)
    # LÍNEA 58 → ver duda 2 más abajo.

    if faltan:
        # Si el conjunto "faltan" tiene algo → True → entra en el if.
        # Si está vacío → False → se salta el if.
        raise DataQualityError(f"Faltan columnas obligatorias: {sorted(faltan)}")
        # Lanzamos nuestro error. La función se DETIENE aquí: no ejecuta nada más.
        # sorted(faltan) → ordena alfabéticamente para que el mensaje sea legible.

    log.info("Columnas obligatorias presentes: %d", len(obligatorias))
    # Solo se llega aquí si NO faltaba ninguna columna.


# ════════════════════════════════════════════════════════════
# MAIN: el ÚNICO sitio donde se ATRAPAN los errores
# ════════════════════════════════════════════════════════════

def main() -> int:
# Devuelve un número entero (int): el código de salida.
#   0 = todo bien   1 = error detectado por nosotros   2 = error inesperado

    log.info("Inicio")

    try:
        # Todo el trabajo del programa va DENTRO del try.
        # Si CUALQUIER línea de aquí dentro (o de las funciones que llama)
        # lanza un error, Python salta directamente a los except de abajo.

        ruta = RAIZ / "data" / "input" / "activos_sucios.csv"
        df = leer_csv(ruta)

        comprobar_columnas(df, ["asset", "status", "scope", "score"])                 # caso A → pasa
        comprobar_columnas(df, ["asset", "status", "scope", "score", "fecha_alta"])   # caso B → raise

        log.info("Fin: ejecución correcta")
        # Solo se llega aquí si NADA ha fallado. Por eso el log ya no miente.
        return 0

    except PipelineError as e: # OJO!!!!
        # Atrapa NUESTROS errores (PipelineError y toda su familia: DataQualityError).
        # Ya llevan un mensaje claro, así que basta con escribirlo.
        log.error("Pipeline detenido: %s", e)
        # e → el error atrapado; %s escribe su mensaje:
        #     "Faltan columnas obligatorias: ['fecha_alta']"
        return 1

    except Exception: # OJO!!!!
        # Atrapa CUALQUIER OTRO error que no hayamos previsto
        # (un fallo de programación, una división entre 0...).
        log.exception("Error inesperado")
        # log.exception = log.error + el traceback completo, escrito en el LOG.
        # Como no sabemos qué ha pasado, guardamos todo el detalle.
        return 2


# ════════════════════════════════════════════════════════════
# PUNTO DE ENTRADA
# ════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Solo se ejecuta si lanzas ESTE fichero directamente (python practica_excepciones.py),
    # no si otro fichero lo importa.
    sys.exit(main())
    # Ejecuta main(), recoge el número que devuelve (0, 1 o 2)
    # y se lo entrega al sistema operativo como código de salida.
    # launcher.bat lo comprueba con "if errorlevel 1" para saber si ha fallado.