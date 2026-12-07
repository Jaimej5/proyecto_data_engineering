import pandas as pd
import pytest

from comunes import DataQualityError
from transformacion import SIN_AREA, enriquecer, kpi_por_area

# Datos mínimos inventados: 3 activos, uno de ellos (A3) sin área
VALIDOS = pd.DataFrame({"asset": ["A1", "A2", "A3"], "score": [95.0, 80.0, 92.0]})
ORGS = pd.DataFrame({"asset": ["A1", "A2"], "area": ["CIO", "CIO"]})


def test_enriquecer_conserva_filas_y_marca_sin_area():
    resultado = enriquecer(VALIDOS, ORGS)
    assert len(resultado) == 3                  # no se pierde A3
    assert resultado["area"].isna().sum() == 1  # A3 queda sin área


def test_enriquecer_falla_si_organizaciones_tiene_duplicados():
    orgs_rotas = pd.DataFrame({"asset": ["A1", "A1"], "area": ["CIO", "IBO"]})
    with pytest.raises(DataQualityError):
        enriquecer(VALIDOS, orgs_rotas)
    # pytest.raises → "este bloque TIENE QUE lanzar DataQualityError".
    # Si lo lanza → el test pasa. Si NO lo lanza → el test falla.
    # Es tu prueba 2.D (añadir AF001 duplicado) pero automática.


def test_kpi_por_area_no_pierde_activos_sin_area():
    kpi = kpi_por_area(enriquecer(VALIDOS, ORGS), umbral=90)
    assert kpi["denominador"].sum() == 3
    assert SIN_AREA in set(kpi["area"])
    # El fallo de tu transformaciones.py original: groupby descartaba los sin área


def test_kpi_por_area_calcula_porcentaje():
    kpi = kpi_por_area(enriquecer(VALIDOS, ORGS), umbral=90).set_index("area")
    # set_index("area") → para poder buscar por nombre: kpi.loc["CIO", ...]
    assert kpi.loc["CIO", "kpi"] == 50.0        # A1 cumple (95), A2 no (80) → 1/2
    assert kpi.loc[SIN_AREA, "kpi"] == 100.0    # A3 cumple (92) → 1/1