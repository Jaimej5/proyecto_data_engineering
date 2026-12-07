from calculos import calcular_kpi, evaluar_kpi


def test_kpi_redondea_a_dos_decimales():
    assert calcular_kpi(2, 3) == 66.67
    # 2/3*100 = 66.6666... → redondeado a 66.67 (el KPI de CIO)


def test_kpi_cien_por_cien():
    assert calcular_kpi(5, 5) == 100.0


def test_kpi_cero_por_ciento():
    assert calcular_kpi(0, 5) == 0.0
    # Comprueba que quitar el "if numerador == 0" no ha roto nada


def test_kpi_sin_universo_devuelve_none():
    assert calcular_kpi(0, 0) is None
    # El cambio del paso 2: sin denominador no hay KPI, no un 0 %


def test_evaluar_kpi_sin_universo_no_cumple():
    assert evaluar_kpi("X", 0, 0, 95.0)["cumple"] is False
    # Y si no hay KPI, tampoco "cumple" (y no explota comparando None >= 95)