from calculos import calcular_kpi, evaluar_kpi


def main():

    print("=== CÁLCULO DE KPIs ===")

    ctio070 = evaluar_kpi(
        nombre="CTIO070",
        numerador=947,
        denominador=1000,
        objetivo=95.0
    )

    ctio058 = evaluar_kpi(
        nombre="CTIO058",
        numerador=845,
        denominador=900,
        objetivo=90.0
    )

    ctio177 = evaluar_kpi(
        nombre="CTIO177",
        numerador=378,
        denominador=400,
        objetivo=95.0
    )

    print(ctio070)

    print(
        f"{ctio070['nombre']}: "
        f"{ctio070['resultado']:.2f}% "
        f"- Cumple: {ctio070['cumple']}"
    )

    print(ctio058)

    print(
        f"{ctio058['nombre']}: "
        f"{ctio058['resultado']:.2f}% "
        f"- Cumple: {ctio058['cumple']}"
    )

    print(ctio177)

    print(
        f"{ctio177['nombre']}: "
        f"{ctio177['resultado']:.2f}% "
        f"- Cumple: {ctio177['cumple']}"
    )


if __name__ == "__main__":
    main()