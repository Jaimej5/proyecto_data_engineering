# ============================================================
# PYTHON APLICADO A DATOS
# TIPOS DE DATOS Y FUNCIONES
# ============================================================


# ============================================================
# 1. TIPOS DE DATOS SIMPLES
# ============================================================

nombre_kpi = "CTIO070"       # str
numerador = 947               # int
denominador = 1000            # int
objetivo = 95.0               # float
cumple = False                # bool
observaciones = None          # NoneType


print("=== TIPOS SIMPLES ===")

print(nombre_kpi, type(nombre_kpi))
print(numerador, type(numerador))
print(denominador, type(denominador))
print(objetivo, type(objetivo))
print(cumple, type(cumple))
print(observaciones, type(observaciones))


# ============================================================
# 2. CONVERSIONES DE TIPOS
# ============================================================

numero_texto = "947"

numero_entero = int(numero_texto)
numero_decimal = float(numero_texto)
numero_convertido_texto = str(numero_entero)

print("\n=== CONVERSIONES ===")

print(numero_texto, type(numero_texto))
print(numero_entero, type(numero_entero))
print(numero_decimal, type(numero_decimal))
print(numero_convertido_texto, type(numero_convertido_texto))


# ============================================================
# 3. LISTAS
# Colección ordenada y modificable
# ============================================================

estados_validos = [
    "Production",
    "Disuse/Inactive"
]

print("\n=== LISTA ===")

print(estados_validos)
print(type(estados_validos))

print("Primer estado:", estados_validos[0])
print("Número de estados:", len(estados_validos))

print(
    "¿Production es válido?",
    "Production" in estados_validos
)


# ============================================================
# 4. TUPLAS
# Colección ordenada e inmutable
# ============================================================

entornos = (
    "PRO",
    "PRE"
)

print("\n=== TUPLA ===")

print(entornos)
print(type(entornos))


# ============================================================
# 5. DICCIONARIOS
# Representan datos mediante clave -> valor
# ============================================================

activo = {
    "id": "00127",
    "status": "Production",
    "scope": "Owner",
    "score": 97.5,
    "critical": True,
    "observations": None
}

print("\n=== DICCIONARIO ===")

print(activo)
print(type(activo))

print("ID:", activo["id"])
print("Status:", activo["status"])
print("Score:", activo["score"])


# ============================================================
# 6. LISTA DE DICCIONARIOS
# Estructura similar a una tabla
# ============================================================

activos = [
    {
        "id": "00127",
        "status": "Production",
        "scope": "Owner"
    },
    {
        "id": "00128",
        "status": "Development",
        "scope": "Owner"
    },
    {
        "id": "00129",
        "status": "Production",
        "scope": "Not Owner"
    }
]

print("\n=== LISTA DE DICCIONARIOS ===")

print(activos)

print("Primer activo:")
print(activos[0])

print("Status del primer activo:")
print(activos[0]["status"])