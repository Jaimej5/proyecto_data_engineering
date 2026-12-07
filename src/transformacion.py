"""
Transformaciones sobre los activos válidos:
enriquecimiento con el área y cálculo del KPI por área.
"""

import logging

import pandas as pd

from calculos import calcular_kpi
from comunes import DataQualityError      # el MISMO DataQualityError de todo el proyecto

log = logging.getLogger("transformacion")

SIN_AREA = "(sin área)"
# Constante: el texto que usaremos para los activos que no tienen área.
# En MAYÚSCULAS porque no cambia. Si mañana quieres "SIN ÁREA", se cambia en un solo sitio.


# ============================================================
# 1. AVISO: organizaciones que no corresponden a ningún activo
# ============================================================

def avisar_referencias_huerfanas(orgs: pd.DataFrame, activos: pd.DataFrame) -> None:
    """Aviso (no error): assets de organizaciones que no existen en activos."""

    huerfanos = set(orgs["asset"]) - set(activos["asset"])
    # La misma resta de conjuntos que en comprobar_columnas:
    #   assets de organizaciones − assets de activos = los que sobran en organizaciones
    #   {AF001, AF002, AF003, AF005, AF006, AF008, AF999} − {AF001 ... AF009} = {AF999}

    if huerfanos:
        log.warning("Organizaciones sin activo: %d %s", len(huerfanos), sorted(huerfanos))
        # Es un WARNING, no un raise: AF999 no afecta al resultado.
        # Es el caso "aviso" de los tres tipos de problema de la lección 2.


# ============================================================
# 2. ENRIQUECER: añadir área y país a cada activo válido
# ============================================================

def enriquecer(validos: pd.DataFrame, orgs: pd.DataFrame) -> pd.DataFrame:
    """Añade área y país a cada activo válido. Lanza error si el merge no es fiable."""

    # ── Comprobación ANTES del merge: ¿hay assets repetidos en organizaciones? ──
    duplicados = orgs.loc[orgs["asset"].duplicated(), "asset"]
    # orgs["asset"].duplicated() → True en las filas cuyo asset ya había aparecido antes
    # orgs.loc[esas filas, "asset"] → los nombres de esos assets repetidos

    if not duplicados.empty:
        # .empty → True si no hay ninguno. "not ... empty" → "si hay alguno"
        raise DataQualityError(
            f"organizaciones tiene assets repetidos: {sorted(set(duplicados))}"
        )
        # PROBLEMA ESTRUCTURAL: si AF001 tuviera dos áreas, ¿cuál es la buena?
        # No se puede decidir → el pipeline se detiene diciendo QUÉ asset está repetido.

    # ── El merge ──
    enriquecidos = validos.merge(orgs, on="asset", how="left", validate="many_to_one")
    # how="left"  → conserva TODOS los activos válidos, tengan área o no
    # validate="many_to_one" → cada asset de organizaciones tiene que ser único.
    #   Pandas lo vuelve a comprobar: doble seguridad.

    # ── Comprobación DESPUÉS del merge: ¿ha cambiado el número de filas? ──
    if len(enriquecidos) != len(validos):
        raise DataQualityError(
            f"El merge ha cambiado el nº de filas: {len(validos)} → {len(enriquecidos)}"
        )
        # Es tu assert de transformaciones.py, pero ahora no se puede desactivar.

    # ── Aviso: activos válidos que se han quedado sin área ──
    sin_area = enriquecidos["area"].isna().sum()
    if sin_area > 0:
        log.warning("Activos válidos sin área: %d", sin_area)
        # Con tus datos no pasa: los 5 válidos están en organizaciones.

    log.info("Activos enriquecidos: %d", len(enriquecidos))
    return enriquecidos


# ============================================================
# 3. KPI POR ÁREA: % de activos con score >= umbral
# ============================================================

def kpi_por_area(enriquecidos: pd.DataFrame, umbral: float) -> pd.DataFrame:
    """KPI por área: % de activos con score >= umbral. Los activos sin área no se pierden."""

    df = enriquecidos.copy()

    df["area"] = df["area"].fillna(SIN_AREA)
    # fillna → rellena los vacíos con el texto "(sin área)".
    # Sin esto, groupby DESCARTARÍA esas filas (por defecto ignora los vacíos)
    # y el KPI tendría menos activos de los que hay, sin avisar.

    df["cumple_score"] = df["score"] >= umbral
    # Columna True/False: ¿este activo cumple? El umbral sale de config.toml.

    kpi = (
        df.groupby("area")
        .agg(
            numerador=("cumple_score", "sum"),    # cuántos cumplen (True cuenta como 1)
            denominador=("asset", "count"),        # cuántos activos hay en el área
        )
        .reset_index()
        # reset_index → "area" vuelve a ser una columna normal (no el índice)
    )
    # Resultado con tus datos:
    #   area     numerador  denominador
    #   CIO          2           3        (AF001 97.5 ✓, AF002 92 ✓, AF006 84 ✗)
    #   IBO          1           1        (AF005 95 ✓)
    #   IT Risk      1           1        (AF008 91.5 ✓)

    kpi["kpi"] = [
        calcular_kpi(n, d) for n, d in zip(kpi["numerador"], kpi["denominador"])
    ]
    # Esto es una "list comprehension": un bucle for en una línea que construye una lista.
    #   zip(...) → empareja numerador y denominador fila a fila: (2, 3), (1, 1), (1, 1)
    #   calcular_kpi(n, d) para cada pareja → [66.67, 100.0, 100.0]
    # Es lo mismo que:
    #   resultados = []
    #   for n, d in zip(kpi["numerador"], kpi["denominador"]):
    #       resultados.append(calcular_kpi(n, d))
    #   kpi["kpi"] = resultados

    # ── Reconciliación del KPI: la suma de denominadores = todos los activos válidos ──
    if kpi["denominador"].sum() != len(enriquecidos):
        raise DataQualityError("La suma de denominadores no coincide con los activos válidos")
        # 3 + 1 + 1 = 5 activos válidos ✓. Si no cuadrara, algún activo
        # se habría perdido por el camino.

    return kpi


# ============================================================
# PRUEBA RÁPIDA: solo se ejecuta con "python src/transformacion.py"
# Cuando pipeline.py importe este fichero, este bloque NO se ejecuta.
# ============================================================

if __name__ == "__main__":
    from comunes import RAIZ, cargar_config, configurar_logging
    from limpieza_v2 import cargar, construir_reglas, limpiar, separar, validar

    configurar_logging("transformacion.log")
    cfg = cargar_config()

    activos = limpiar(cargar(RAIZ / cfg["rutas"]["activos"], cfg["reglas"]["columnas_obligatorias"]))
    orgs = cargar(RAIZ / cfg["rutas"]["organizaciones"], cfg["reglas"]["columnas_organizaciones"])
    validos, _ = separar(validar(activos, construir_reglas(cfg)))
    # "_" → un nombre para "esto no lo voy a usar". separar devuelve 2 cosas
    #       y aquí solo nos interesan los válidos.

    avisar_referencias_huerfanas(orgs, activos)
    enriquecidos = enriquecer(validos, orgs)
    print(kpi_por_area(enriquecidos, cfg["reglas"]["umbral_score"]))