# ════════════════════════════════════════════════════════════
# IMPORTS: herramientas que vamos a usar
# ════════════════════════════════════════════════════════════

import logging
# Línea 1. Trae el módulo "logging", que viene con Python (no hay que instalarlo).
# Es la "caja de herramientas" para escribir logs.
# Después lo usamos como logging.algo: logging.basicConfig, logging.INFO...

from pathlib import Path
# Línea 2. De la caja "pathlib" saca solo la herramienta "Path".
# Path representa una ruta de fichero o carpeta y sabe unir trozos
# con "/" usando el separador correcto en Windows (\) o en Linux (/).

import pandas as pd # no saben trabajar con tablas. Para leer el CSV como una tabla y hacerle preguntas (cuántas filas hay, cuántas están duplicadas, cuántos vacíos tiene cada columna) hace falta pandas


# ════════════════════════════════════════════════════════════
# RUTAS
# ════════════════════════════════════════════════════════════

RAIZ = Path(__file__).resolve().parents[1]
# Línea 4. Calcula la carpeta raíz del proyecto, la ejecutes desde donde la ejecutes.
#   __file__   → ruta de ESTE fichero: ...\src\practica_logging.py
#   .resolve() → la convierte en ruta completa: C:\Users\jaime\...\src\practica_logging.py
#   .parents   → lista de carpetas "padre", de la más cercana a la más lejana:
#       parents[0] = C:\...\proyecto_data_engineering\src
#       parents[1] = C:\...\proyecto_data_engineering          ← esta es RAIZ
#       parents[2] = C:\...\Documents

CARPETA_LOGS = RAIZ / "logs" # Une RAIZ + "logs" → C:\...\proyecto_data_engineering\logs

CARPETA_LOGS.mkdir(exist_ok=True)
# Línea 6. AHORA sí crea la carpeta en disco (mkdir).
# exist_ok=True significa "si ya existe, no pasa nada, sigue".
#   Sin exist_ok=True → la PRIMERA ejecución crea la carpeta,
#                       la SEGUNDA falla con FileExistsError porque ya existe.
#   Con exist_ok=True → funciona siempre: la crea si falta y la deja si ya está.
# Hace falta porque FileHandler (más abajo) NO crea carpetas:
# si "logs" no existiera, fallaría al intentar escribir practica.log.


# ════════════════════════════════════════════════════════════
# CONFIGURACIÓN DEL LOGGING: se hace UNA vez, al arrancar
# ════════════════════════════════════════════════════════════

logging.basicConfig(

    level=logging.INFO, #   DEBUG=10  INFO=20  WARNING=30  ERROR=40  CRITICAL=50
    
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    # Línea 10. PLANTILLA de cada línea del log. Cada %(...)s es un hueco
    # que logging rellena solo:
    #   %(asctime)s      → fecha y hora     2026-12-06 18:26:13,629
    #   %(levelname)-8s  → nivel            INFO / WARNING / ERROR
    #                      (-8 = ocupa 8 caracteres alineados a la izquierda, para que las columnas queden rectas)
    #   %(name)s         → nombre del logger  practica
    #   %(message)s      → el texto que tú escribes en log.info("...")

    handlers=[
    # Línea 11. DESTINOS: adónde se envía cada mensaje. Es una lista,
    # así que cada mensaje va a TODOS los destinos de la lista.

        logging.FileHandler(CARPETA_LOGS / "practica.log", encoding="utf-8"),
        # Línea 12. Destino 1: el fichero logs\practica.log
        # mode no se indica → vale "a" → añade al final, no borra lo anterior.
        # encoding="utf-8" → para que tildes y ñ se guarden bien.

        logging.StreamHandler(),
        # Línea 13. Destino 2: la consola (la terminal donde ejecutas).
    ],
)


# ════════════════════════════════════════════════════════════
# CREAR EL LOGGER: el "objeto" con el que escribes
# ════════════════════════════════════════════════════════════

log = logging.getLogger("practica")
# Crea un logger llamado "practica". Ese nombre aparece en %(name)s.
# Cuando tengas varios ficheros (extract.py, validate.py...), cada uno tendrá su propio nombre y en el log sabrás de qué fichero viene cada línea.


# ════════════════════════════════════════════════════════════
# ESCRIBIR MENSAJES
# ════════════════════════════════════════════════════════════

log.debug("Esto es DEBUG")       # nivel 10 < 20 → el filtro lo descarta
log.info("Esto es INFO")         
log.warning("Esto es WARNING")   
log.error("Esto es ERROR")       


# ════════════════════════════════════════════════════════════
# USAR EL LOG CON DATOS REALES
# ════════════════════════════════════════════════════════════

df = pd.read_csv(RAIZ / "data" / "input" / "activos_sucios.csv")
# Lee el CSV y lo guarda en un DataFrame (una tabla) llamado df.
log.debug("Columnas: %s", list(df.columns)) # no sale por el nivel

log.info("Leído activos_sucios.csv: %d filas, %d columnas", *df.shape) # %d es con shape, que muestra las filas y columnas del DataFrame respectivamente. El * es para desempaquetar (x, y) y darle 2 valores en vez de 1 tupla
#log.info("... %d filas, %d columnas", df.shape[0], df.shape[1])

duplicados = df.duplicated().sum() #.duplicated() ABSOLUTAMENTE TODA LA FILA

if duplicados > 0:
    log.warning("Detectadas %d filas duplicadas", duplicados)
    # Solo avisa si hay alguno. Si hay 0, no escribe nada.

nulos = df.isna().sum()
# isna() → tabla de True/False: True donde la celda está vacía.
# .sum() → suma por columna → nº de vacíos de cada columna

for columna, n in nulos[nulos > 0].items():
    # nulos[nulos > 0] → se queda solo con las columnas que tienen algún vacío
    # .items()         → devuelve pares (nombre_columna, número)
    # Cada vuelta del bucle: columna="status", n=2 → luego "org_information", 2...
    log.warning("Columna '%s': %d nulos", columna, n)
        # %string
        # %d entero
        # %float
        # %.2f float con dos cifras

# TAREA 1.C
nulos_antes = df["score"].isna().sum()

df["score"] = pd.to_numeric(df["score"], errors="coerce") #coerce: "si algo no se puede convertir a número, ponlo como vacío (NaN) y sigue sin quejarte"

nulos_despues = df["score"].isna().sum()

log.info("Score: %d valores no numéricos convertidos a nulo", nulos_despues-nulos_antes)

# TAREA 2
estados_validos = ["production", "development", "disuse/inactive"]

status_limpio = df["status"].str.strip().str.lower()
# Paso 1: quita espacios y pasa a minúsculas (lo haces igual en limpieza.py)

invalidos = status_limpio[~status_limpio.isin(estados_validos)]
# Paso 2: quédate con los que NO están en la lista
#   isin(estados_validos) → True si el valor está en la lista
#   ~                    → invierte: True pasa a False y False a True
#   status_limpio[...]   → se queda solo con las filas que dan True

for valor, veces in invalidos.value_counts(dropna=False).items():
    log.warning("Status no válido: '%s' aparece %d veces", valor, veces)
# Paso 3: cuenta cuántas veces aparece cada valor y avisa de cada uno
#   dropna=False → cuenta también los vacíos (por defecto los ignora)