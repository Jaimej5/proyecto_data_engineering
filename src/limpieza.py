import pandas as pd
from pathlib import Path


ruta = Path("data/input/activos_sucios.csv")

df = pd.read_csv(ruta)

print("=== PRIMERAS FILAS ===")
print(df.head())

print("\n=== DIMENSIONES ===")
print(df.shape)

print("\n=== COLUMNAS ===")
print(df.columns)

print("\n=== TIPOS ===")
print(df.dtypes)

print("\n=== INFORMACIÓN GENERAL ===")
df.info()

print("\n=== NULOS POR COLUMNA ===")
print(df.isna().sum())

print("\n=== DUPLICADOS ===")
print(df.duplicated().sum())

# ============================================================
# 2. LIMPIEZA
# ============================================================

# Eliminar filas duplicadas
df = df.drop_duplicates()

# Eliminar espacios al principio/final
df["status"] = df["status"].str.strip()
df["scope"] = df["scope"].str.strip()

# Normalizar mayúsculas/minúsculas
df["status"] = df["status"].str.lower()
df["scope"] = df["scope"].str.lower()

# Convertir score a número
df["score"] = pd.to_numeric(
    df["score"],
    errors="coerce"
)

# Convertir Yes/No a booleanos
df["critical"] = df["critical"].map({
    "Yes": True,
    "No": False
})


print("\n=== DATASET LIMPIO ===")
print(df)

print("\n=== DIMENSIONES ===")
print(df.shape)

print("\n=== TIPOS ===")
print(df.dtypes)

print("\n=== NULOS ===")
print(df.isna().sum())

# ============================================================
# 3. VALIDACIONES
# PASO 1: VALIDAR STATUS
# ============================================================

# Estados que consideramos válidos
estados_validos = [
    "production",
    "development",
    "disuse/inactive"
]

# Por cada fila, Registros cuyo status existe,pero NO pertenece a los valores permitidos
status_invalidos = df[
    df["status"].isna() # ademas el registro tiene algun valor en status?(nulos=NaN)
    | ~df["status"].isin(estados_validos)
] # todo lo que no tenga valor Y sea un estado válido, aparecera en la matriz de invalidos, solo status invalidos Y vacios

print("\n=== STATUS INVÁLIDOS ===")
print(status_invalidos)

# ============================================================
# PASO 2: VALIDAR SCOPE
# ============================================================

scopes_validos = [
    "owner",
    "not owner"
]

scope_invalidos = df[
    df["scope"].isna()
    | ~df["scope"].isin(scopes_validos)
]

print("\n=== SCOPE INVÁLIDOS ===")
print(scope_invalidos)

# ============================================================
# PASO 3: VALIDAR SCORE
# ============================================================

score_invalidos = df[
    df["score"].isna()
    & ~df["score"].between(0, 100) #esta vacío Y esta en el rango
]

print("\n=== SCORE FUERA DE RANGO ===")
print(score_invalidos)

# ============================================================
# PASO 4: VALIDAR CAMPOS OBLIGATORIOS
# ============================================================

campos_obligatorios = [
    "asset",
    "status",
    "scope",
    "score"
]

registros_incompletos = df[
   df[campos_obligatorios].isna().any(axis=1) # axis=1 ==> comprueba cada fila a ver si al menos 1 de sus campos de df esta vacio 
]

print("\n=== REGISTROS CON CAMPOS OBLIGATORIOS VACÍOS ===")
print(registros_incompletos)

# ============================================================
# PASO 5: CREAR INDICADOR GLOBAL DE VALIDEZ
# ============================================================

# Inicialmente lo creamos y suponemos que todos los registros son válidos
df["es_valido"] = True


# ============================================================
# VALIDACIÓN STATUS
# ============================================================

# El registro es inválido si:
# - status es nulo
# O
# - status no pertenece a los estados permitidos

df.loc[
    df["status"].isna()
    | ~df["status"].isin(estados_validos),
    "es_valido"
] = False


# ============================================================
# VALIDACIÓN SCOPE
# ============================================================

# El registro es inválido si:
# - scope es nulo
# O
# - scope no pertenece a los scopes permitidos

df.loc[
    df["scope"].isna()
    | ~df["scope"].isin(scopes_validos),
    "es_valido"
] = False


# ============================================================
# VALIDACIÓN SCORE
# ============================================================

# El registro es inválido si:
# - score es nulo
# O
# - score está fuera del rango 0-100

df.loc[
    df["score"].isna()
    | ~df["score"].between(0, 100),
    "es_valido"
] = False


# ============================================================
# VALIDACIÓN ASSET
# ============================================================

# Asset es obligatorio.
# Si asset es nulo, el registro es inválido.

df.loc[
    df["asset"].isna(),
    "es_valido"
] = False

# ============================================================
# VALIDACIÓN ORG_INFORMATION
# ============================================================

# org_information es obligatorio cuando:
# - status es production o disuse/inactive
# Y
# - scope es owner

df.loc[
    df["status"].isin([
        "production",
        "disuse/inactive"
    ])
    & (df["scope"] == "owner")
    & df["org_information"].isna(),
    "es_valido"
] = False

# ============================================================
# MOSTRAR RESULTADO
# ============================================================

print("\n=== VALIDEZ GLOBAL DEL DATASET ===")

print(df)

# ============================================================
# PASO 6: SEPARAR REGISTROS VÁLIDOS Y ERRÓNEOS
# ============================================================

# Registros que cumplen todas las reglas de calidad
df_validos = df[
    df["es_valido"]
].copy()

# Registros que incumplen al menos una regla
df_errores = df[
    ~df["es_valido"]
].copy()


print("\n=== REGISTROS VÁLIDOS ===")
print(df_validos)

print("\n=== REGISTROS CON ERRORES ===")
print(df_errores)

# ============================================================
# PASO 7: MOTIVO DEL ERROR
# ============================================================

df["error_calidad"] = "" # Creamos 1 ccolumna vacía

# STATUS
df.loc[
    df["status"].isna(),
    "error_calidad"
] += "status no informado; "

df.loc[
    df["status"].notna() # Para que no entren
    & ~df["status"].isin(estados_validos),
    "error_calidad"
] += "status no válido; "


# SCOPE
df.loc[
    df["scope"].isna(),
    "error_calidad"
] += "scope no informado; "

df.loc[
    df["scope"].notna()
    & ~df["scope"].isin(scopes_validos),
    "error_calidad"
] += "scope no válido; "


# SCORE
df.loc[
    df["score"].isna(),
    "error_calidad"
] += "score no informado o no numérico; "

df.loc[
    df["score"].notna()
    & ~df["score"].between(0, 100),
    "error_calidad"
] += "score fuera de rango; "


# ASSET
df.loc[
    df["asset"].isna(),
    "error_calidad"
] += "asset no informado; "

#ORG
df.loc[
    df["status"].isin([
        "production",
        "disuse/inactive"
    ])
    & (df["scope"] == "owner")
    & df["org_information"].isna(),
    "error_calidad"
] += "org_information no informado; "

print("\n=== ERRORES DE CALIDAD ===")

print(df)

# ============================================================
# PASO 8: GENERAR DATASETS FINALES DE CALIDAD
# ============================================================

# Registros que cumplen todas las validaciones, ya creados en el paso 6, pero los volvemos a crear para reutilizarlos
df_validos = df[
    df["es_valido"]
].copy()

# Registros que incumplen una o más validaciones, ya creados en el paso 6, pero los volvemos a crear para reutilizarlos
df_errores = df[
    ~df["es_valido"]
].copy()


print("\n=== DATASET VÁLIDO ===")
print(df_validos)

print("\n=== DATASET DE ERRORES ===")
print(df_errores)

# ============================================================
# PASO 9: EXPORTAR RESULTADOS DE CALIDAD
# ============================================================

from pathlib import Path


# Rutas de salida
ruta_validos_csv = Path(
    "data/output/activos_limpios.csv"
)

ruta_validos_excel = Path(
    "data/output/activos_limpios.xlsx"
)

ruta_errores = Path(
    "data/output/errores_calidad.csv"
)


# Exportar registros válidos a CSV > openpyxl
df_validos.to_csv(
    ruta_validos_csv,
    index=False
)


# Exportar registros válidos a Excel
df_validos.to_excel(
    ruta_validos_excel,
    index=False
)


# Exportar registros erróneos a CSV
df_errores.to_csv(
    ruta_errores,
    index=False
)


print("\n=== FICHEROS GENERADOS ===")

print(f"Dataset limpio CSV:   {ruta_validos_csv}")
print(f"Dataset limpio Excel: {ruta_validos_excel}")
print(f"Errores de calidad:   {ruta_errores}")

#prueba