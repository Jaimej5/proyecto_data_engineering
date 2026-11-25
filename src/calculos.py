# ============================================================
# FUNCIONES DE CÁLCULO
# ============================================================


def calcular_kpi(
    numerador: int,
    denominador: int,
    decimales: int = 2
) -> float:
    """
    Calcula un KPI porcentual.

    numerador:
        Número de registros que cumplen.

    denominador:
        Número total de registros analizados.

    decimales:
        Número de decimales del resultado.
    """
    if numerador == 0:
        return 0.0
    
    if denominador == 0:
        return 0.0

    resultado = numerador / denominador * 100

    return round(resultado, decimales)


def evaluar_kpi(
    nombre: str,
    numerador: int,
    denominador: int,
    objetivo: float
) -> dict:
    """
    Calcula un KPI y determina si cumple su objetivo.
    """

    resultado = calcular_kpi(
        numerador=numerador,
        denominador=denominador
    )

    cumple = resultado >= objetivo

    return {
        "nombre": nombre,
        "numerador": numerador,
        "denominador": denominador,
        "resultado": resultado,
        "objetivo": objetivo,
        "cumple": cumple
    }