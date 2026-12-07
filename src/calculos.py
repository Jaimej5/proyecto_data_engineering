"""Funciones de cálculo de KPIs."""


def calcular_kpi(numerador: int, denominador: int, decimales: int = 2) -> float | None:
    # "-> float | None" = devuelve un número decimal, o None
    """
    Calcula un KPI porcentual: numerador / denominador * 100.

    Devuelve None si el denominador es 0: sin universo no hay KPI que medir
    (devolver 0.0 diría "0 % de cumplimiento", que es falso).
    """
    if denominador == 0:
        return None
    # Se ha quitado el "if numerador == 0: return 0.0" que había antes:
    # 0 / 5 * 100 ya da 0.0 sin ayuda. Era una línea que no aportaba nada.

    return round(numerador / denominador * 100, decimales)


def evaluar_kpi(nombre: str, numerador: int, denominador: int, objetivo: float) -> dict:
    """Calcula un KPI y determina si cumple su objetivo."""
    resultado = calcular_kpi(numerador, denominador)
    cumple = resultado is not None and resultado >= objetivo
    # Si resultado es None, no se puede comparar con >= (daría TypeError).
    # "resultado is not None and ..." → si es None, cumple = False y ni siquiera compara.

    return {
        "nombre": nombre,
        "numerador": numerador,
        "denominador": denominador,
        "resultado": resultado,
        "objetivo": objetivo,
        "cumple": cumple,
    }