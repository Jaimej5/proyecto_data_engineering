import pandas as pd
import pytest

from limpieza_v2 import construir_reglas, limpiar, validar

# Configuración mínima para las reglas (no leemos config.toml: los tests no deben
# depender de un fichero que alguien pueda cambiar)
CFG = {
    "reglas": {
        "estados_validos": ["production", "development", "disuse/inactive"],
        "scopes_validos": ["owner", "not owner"],
    }
}

# Una fila PERFECTA. Cada test la estropea en UNA sola cosa
# y comprueba que se rechaza por ESE motivo.
FILA_BUENA = {
    "asset": "AF001",
    "status": "Production",
    "scope": "Owner",
    "org_information": "Org A",
    "critical": "Yes",
    "score": "95",
    "fecha_alta": "2024-03-15",
}


def procesar(**cambios) -> pd.Series:
    """Limpia y valida UNA fila: la buena con los cambios indicados."""
    # **cambios → recoge lo que le pases con nombre, como un diccionario.
    #   procesar(status="prod")  →  cambios = {"status": "prod"}
    # {**FILA_BUENA, **cambios} → copia la fila buena y SOBRESCRIBE lo que cambie
    df = pd.DataFrame([{**FILA_BUENA, **cambios}])
    return validar(limpiar(df), construir_reglas(CFG)).iloc[0]
    # .iloc[0] → devuelve la primera (y única) fila


def test_fila_buena_es_valida():
    fila = procesar()                       # sin cambios: la fila perfecta
    assert fila["es_valido"]
    assert fila["error_calidad"] == ""


def test_espacios_y_mayusculas_no_invalidan():
    assert procesar(status="  PRODUCTION ")["es_valido"]
    # limpiar() quita espacios y pasa a minúsculas ANTES de validar


@pytest.mark.parametrize(
    "cambios, motivo",
    [
        ({"status": None}, "status no informado"),
        ({"status": "prod"}, "status no válido"),
        ({"scope": "user"}, "scope no válido"),
        ({"score": "ERROR"}, "score no informado o no numérico"),
        ({"score": "150"}, "score fuera de rango"),
        ({"critical": "Si"}, "critical no válido"),
        ({"org_information": None}, "org_information no informado"),
        ({"fecha_alta": None}, "fecha de alta no válida o no informada"),
    ],
)
def test_cada_regla_rechaza_con_su_motivo(cambios, motivo):
    # parametrize → ESTE test se ejecuta 7 VECES, una por cada línea de la lista.
    # En cada vuelta, "cambios" y "motivo" toman los valores de esa línea.
    # Es la lista de reglas de construir_reglas... pero para probarlas.
    fila = procesar(**cambios)
    assert not fila["es_valido"]
    assert motivo in fila["error_calidad"]
    # "in" → comprueba que el motivo APARECE dentro del texto de error_calidad


def test_org_information_no_obligatorio_en_development():
    assert procesar(status="Development", org_information=None)["es_valido"]
    # La regla condicional: en development, org_information puede faltar


def test_duplicados_con_espacios_se_eliminan():
    df = pd.DataFrame([FILA_BUENA, {**FILA_BUENA, "status": " Production "}])
    assert len(limpiar(df)) == 1
    # Tu pregunta del primer día: con el strip ANTES del drop_duplicates,
    # estas dos filas se reconocen como iguales