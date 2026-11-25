# ============================================================
# 7. FUNCIONES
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

    if denominador == 0:
        return 0.0

    resultado = numerador / denominador * 100

    return round(resultado, decimales)


# ============================================================
# 8. LLAMADAS A LA FUNCIÓN
# ============================================================

print("\n=== FUNCIONES ===")

ctio070 = calcular_kpi(
    numerador=947,
    denominador=1000
)

ctio058 = calcular_kpi(
    numerador=845,
    denominador=900
)

ctio177 = calcular_kpi(
    numerador=378,
    denominador=400
)

print(f"CTIO070: {ctio070}%")
print(f"CTIO058: {ctio058}%")
print(f"CTIO177: {ctio177}%")


# ============================================================
# 9. FUNCIÓN QUE UTILIZA OTRA FUNCIÓN
# ============================================================

def evaluar_kpi(
    nombre: str,
    numerador: int,
    denominador: int,
    objetivo: float
) -> dict:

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


# ============================================================
# 10. EVALUACIÓN COMPLETA DE UN KPI
# ============================================================

kpi = evaluar_kpi(
    nombre="CTIO070",
    numerador=947,
    denominador=1000,
    objetivo=95.0
)

print("\n=== EVALUACIÓN KPI ===")

print(kpi)

print(f"KPI: {kpi['nombre']}")
print(f"Numerador: {kpi['numerador']}")
print(f"Denominador: {kpi['denominador']}")
print(f"Resultado: {kpi['resultado']}%")
print(f"Objetivo: {kpi['objetivo']}%")
print(f"Cumple objetivo: {kpi['cumple']}")