from pathlib import Path

import pandas as pd


ruta_activos = Path(
    "data/output/activos_limpios.csv"
)

ruta_organizaciones = Path(
    "data/input/organizaciones.csv"
)


df_activos = pd.read_csv(
    ruta_activos
)

df_organizaciones = pd.read_csv(
    ruta_organizaciones
)


print("=== ACTIVOS ===")
print(df_activos)

print("\n=== ORGANIZACIONES ===")
print(df_organizaciones)

# ============================================================
# PASO 2: MERGE DE ACTIVOS Y ORGANIZACIONES
# ============================================================
print("\n=== ACTIVOS ===")
print(df_activos)

#SQL
df_merge = df_activos.merge(
    df_organizaciones,
    on="asset", # une las filas cuando este campo que es el que coincide coincida...
    how="left" # quiero conservar todos los registos de la tabla izquierda (df_activos) y añadir info de df_organizaciones
)

print("\n=== RESULTADO MERGE ===")
print(df_merge)

# ============================================================
# PASO 3: TIPOS DE MERGE
# ============================================================

# LEFT JOIN
merge_left = df_activos.merge(
    df_organizaciones,
    on="asset",
    how="left" # Todos los activos que partan de df_activos (universo)
)

# INNER JOIN
merge_inner = df_activos.merge(
    df_organizaciones,
    on="asset",
    how="inner" # Todos los activos que existan en las 2 tablas
)

# RIGHT JOIN
merge_right = df_activos.merge(
    df_organizaciones,
    on="asset",
    how="right" # Todos los activos que partan de df_organizaciones (universo)
)

# OUTER JOIN
merge_outer = df_activos.merge(
    df_organizaciones,
    on="asset",
    how="outer" # Todos los activos de las 2 tablas
)


print("\n=== LEFT MERGE ===")
print(merge_left)

print("\n=== INNER MERGE ===")
print(merge_inner)

print("\n=== RIGHT MERGE ===")
print(merge_right)

print("\n=== OUTER MERGE ===")
print(merge_outer)


# ============================================================
# PASO 4: DETECTAR COINCIDENCIAS DEL MERGE
# ============================================================

merge_control = df_activos.merge(
    df_organizaciones,
    on="asset",
    how="outer",
    indicator=True
)

print("\n=== CONTROL DEL MERGE ===")
print(merge_control)

solo_activos = merge_control[
    merge_control["_merge"] == "left_only"
]

solo_organizaciones = merge_control[
    merge_control["_merge"] == "right_only"
]

coinciden = merge_control[
    merge_control["_merge"] == "both"
]

print("\n=== SOLO ACTIVOS ===")
print(solo_activos)

print("\n=== SOLO ORGANIZACIONES ===")
print(solo_organizaciones)

print("\n=== COINCIDEN EN AMBOS ===")
print(coinciden)


# ============================================================
# PASO 5: VALIDAR CARDINALIDAD
# ============================================================

print("\n=== CARDINALIDAD ===")

print(
    "Assets duplicados en activos:",
    df_activos["asset"].duplicated().sum()
)

print(
    "Assets duplicados en organizaciones:",
    df_organizaciones["asset"].duplicated().sum()
)


df_merge_validado = df_activos.merge(
    df_organizaciones,
    on="asset",
    how="left",
    validate="one_to_one"
)


print("\nFilas antes del merge:")
print(len(df_activos))

print("\nFilas después del merge:")
print(len(df_merge_validado))

print("\n=== MERGE VALIDADO ===")
print(df_merge_validado)


# ============================================================
# PASO 6: GROUPBY Y AGREGACIONES
# ============================================================

activos_por_area = (
    df_merge_validado
    .groupby("area")
    .size() # cuenta filas
)

print("\n=== ACTIVOS POR ÁREA ===")
print(activos_por_area)

score_medio_por_area = (
    df_merge_validado
    .groupby("area")["score"]
    .mean()
)

print("\n=== SCORE MEDIO POR ÁREA ===")
print(score_medio_por_area)

activos_unicos_por_area = (
    df_merge_validado
    .groupby("area")["asset"]# grupos por area diferenciando por asset
    .nunique() # valores diferentes
)

print("\n=== ACTIVOS ÚNICOS POR ÁREA ===")
print(activos_unicos_por_area)

resumen_area = (
    df_merge_validado
    .groupby("area")
    .agg(
        numero_registros=("asset", "size"),
        activos_unicos=("asset", "nunique"),
        score_medio=("score", "mean")
    )
    .reset_index()
)

print("\n=== RESUMEN POR ÁREA ===")
print(resumen_area)


# ============================================================
# PASO 7: KPI AGRUPADO POR ÁREA
# ============================================================

df_merge_validado["cumple_score"] = (
    df_merge_validado["score"] >= 90
)

# ============================================================
# PASO 7: KPI AGRUPADO POR ÁREA
# ============================================================

# Un activo cumple cuando su score es >= 90
df_merge_validado["cumple_score"] = (
    df_merge_validado["score"] >= 90
)


# Calcular numerador y denominador por área
kpi_area = (
    df_merge_validado
    .groupby("area")
    .agg(
        numerador=("cumple_score", "sum"),
        denominador=("asset", "nunique")
    )
    .reset_index() # reseteamos
)


# Calcular porcentaje
kpi_area["kpi"] = (
    kpi_area["numerador"]
    / kpi_area["denominador"]
    * 100
)


# Redondear a dos decimales
kpi_area["kpi"] = (
    kpi_area["kpi"]
    .round(2)
)


print("\n=== KPI SCORE >= 90 POR ÁREA ===")
print(kpi_area)


# ============================================================
# PASO 8: PRUEBAS AUTOMÁTICAS
# ============================================================

print("\n=== PRUEBAS AUTOMÁTICAS ===")

# merge 1:1
assert len(df_merge_validado) == len(df_activos), (
    "ERROR: El merge ha modificado el número de filas."
)

# asset unico
assert not df_merge_validado["asset"].duplicated().any(), (
    "ERROR: Existen assets duplicados después del merge."
)

# N < D
assert (
    kpi_area["numerador"]
    <= kpi_area["denominador"]
).all(), (
    "ERROR: Existe un numerador superior al denominador."
)

#0 < KPI < 100
assert kpi_area["kpi"].between(0, 100).all(), (
    "ERROR: Existen KPIs fuera del rango 0-100."
)

# D != 0
assert (
    kpi_area["denominador"] > 0
).all(), (
    "ERROR: Existe un área con denominador 0."
)

# Áreas esperadas
areas_esperadas = {
    "CIO",
    "IBO",
    "IT Risk"
}

areas_obtenidas = set( # conjunto de valores unicos 
    kpi_area["area"]
)

assert areas_esperadas == areas_obtenidas, (
    "ERROR: Las áreas obtenidas no coinciden con las esperadas."
)

print("OK")


# ============================================================
# PASO 9: ORGANIZAR LAS PRUEBAS EN UNA FUNCIÓN
# ============================================================

def validar_resultados(
    df_activos: pd.DataFrame,
    df_merge: pd.DataFrame,
    kpi_area: pd.DataFrame
) -> None:
    """
    Valida que el resultado del proceso cumpla
    las reglas de calidad esperadas.
    """

    # --------------------------------------------------------
    # 1. El merge 1:1 debe conservar el número de filas
    # --------------------------------------------------------

    assert len(df_merge) == len(df_activos), (
        "ERROR: El merge ha modificado el número de filas."
    )


    # --------------------------------------------------------
    # 2. Asset debe continuar siendo único
    # --------------------------------------------------------

    assert not df_merge["asset"].duplicated().any(), (
        "ERROR: Existen assets duplicados después del merge."
    )


    # --------------------------------------------------------
    # 3. Numerador <= denominador
    # --------------------------------------------------------

    assert (
        kpi_area["numerador"]
        <= kpi_area["denominador"]
    ).all(), (
        "ERROR: Existe un numerador superior al denominador."
    )


    # --------------------------------------------------------
    # 4. KPI entre 0 y 100
    # --------------------------------------------------------

    assert kpi_area["kpi"].between(0, 100).all(), (
        "ERROR: Existen KPIs fuera del rango 0-100."
    )


    # --------------------------------------------------------
    # 5. Denominador > 0
    # --------------------------------------------------------

    assert (
        kpi_area["denominador"] > 0
    ).all(), (
        "ERROR: Existe un área con denominador 0."
    )


    # --------------------------------------------------------
    # 6. Comprobar áreas esperadas
    # --------------------------------------------------------

    areas_esperadas = {
        "CIO",
        "IBO",
        "IT Risk"
    }

    areas_obtenidas = set(
        kpi_area["area"]
    )

    assert areas_esperadas == areas_obtenidas, (
        "ERROR: Las áreas obtenidas no coinciden con las esperadas."
    )


# ============================================================
# EJECUTAR LAS PRUEBAS
# ============================================================

print("\n=== PRUEBAS AUTOMÁTICAS ===")

validar_resultados(
    df_activos=df_activos,
    df_merge=df_merge_validado,
    kpi_area=kpi_area
)

print("Todas las pruebas han finalizado correctamente.")


# ============================================================
# PASO 10: RESULTADO FINAL: Salidas
# ============================================================

ruta_dataset_final = Path(
    "data/output/activos_enriquecidos.csv"
)

ruta_resumen_area = Path(
    "data/output/resumen_area.csv"
)

ruta_kpi_area = Path(
    "data/output/kpi_area.csv"
)

ruta_excel = Path(
    "data/output/resultado_transformaciones.xlsx"
)

# guardamos el resultado del merge
df_merge_validado.to_csv(
    ruta_dataset_final,
    index=False
)

# guardamos el resultado del groupby por area
resumen_area.to_csv(
    ruta_resumen_area,
    index=False
)

# guardamos kpi por area
kpi_area.to_csv(
    ruta_kpi_area,
    index=False
)

# hacer Excel con varias hojas
with pd.ExcelWriter(
    ruta_excel,
    engine="openpyxl"
) as writer:

    df_merge_validado.to_excel(
        writer,
        sheet_name="Activos",
        index=False
    )

    resumen_area.to_excel(
        writer,
        sheet_name="Resumen Area",
        index=False
    )

    kpi_area.to_excel(
        writer,
        sheet_name="KPI Area",
        index=False
    )

print("\n=== RESULTADOS GENERADOS ===")

print(f"Dataset enriquecido: {ruta_dataset_final}")
print(f"Resumen por área:    {ruta_resumen_area}")
print(f"KPI por área:        {ruta_kpi_area}")
print(f"Excel completo:      {ruta_excel}")