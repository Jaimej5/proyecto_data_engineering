import csv
from pathlib import Path

import pandas as pd

from calculos import calcular_kpi

ruta = Path("data/input/configuracion.txt")

contenido = ruta.read_text(
    encoding="utf-8"
)

lineas = contenido.splitlines()

nombre_kpi = lineas[0]
objetivo = float(lineas[1])
estado = lineas[2]

print("=== CONFIGURACIÓN ===")
print(f"KPI: {nombre_kpi}")
print(f"Objetivo: {objetivo}")
print(f"Estado: {estado}")

print()
print("=== TIPOS ===")
print(type(nombre_kpi))
print(type(objetivo))
print(type(estado))

ruta_salida = Path("data/output/resumen.txt")

mensaje = (
    f"KPI: {nombre_kpi}\n"
    f"Objetivo: {objetivo}\n"
    f"Estado: {estado}\n"
)

ruta_salida.write_text(
    mensaje,
    encoding="utf-8"
)

#-----------------------------------------------------

# ============================================================
# 1. RUTAS DEL PROYECTO
# ============================================================

ruta_txt = Path("data/input/configuracion.txt")
ruta_csv = Path("data/input/activos.csv")

ruta_salida_txt = Path("data/output/resumen.txt")
ruta_salida_csv = Path("data/output/resultado_kpis.csv")
ruta_salida_excel = Path("data/output/resultado_kpis.xlsx")


# ============================================================
# 2. LECTURA DE TXT
# ============================================================

contenido = ruta_txt.read_text(
    encoding="utf-8"
)

lineas = contenido.splitlines()

nombre_kpi = lineas[0]
objetivo = float(lineas[1])
estado = lineas[2]


print("=== CONFIGURACIÓN ===")

print(f"KPI: {nombre_kpi}")
print(f"Objetivo: {objetivo}")
print(f"Estado: {estado}")


print("\n=== TIPOS ===")

print(type(nombre_kpi))
print(type(objetivo))
print(type(estado))


# ============================================================
# 3. ESCRITURA DE TXT
# ============================================================

mensaje = (
    f"KPI: {nombre_kpi}\n"
    f"Objetivo: {objetivo}\n"
    f"Estado: {estado}\n"
)

ruta_salida_txt.write_text(
    mensaje,
    encoding="utf-8"
)


# ============================================================
# 4. LECTURA DEL CSV
# ============================================================

estados_validos = [
    "Production",
    "Disuse/Inactive"
]

numerador = 0
denominador = 0


with ruta_csv.open(
    mode="r",
    encoding="utf-8",
    newline=""
) as archivo:

    lector = csv.DictReader(archivo)

    for fila in lector:

        # El registro pertenece al universo del KPI
        if (
            fila["status"] in estados_validos
            and fila["scope"] == "Owner"
        ):

            denominador += 1

            # El registro además cumple el requisito
            if fila["org_information"] != "":
                numerador += 1


# ============================================================
# 5. CÁLCULO DEL KPI
# ============================================================

resultado = calcular_kpi(
    numerador=numerador,
    denominador=denominador
)


print("\n=== RESULTADO KPI ===")

print(f"KPI: {nombre_kpi}")
print(f"Numerador: {numerador}")
print(f"Denominador: {denominador}")
print(f"Resultado: {resultado:.2f}%")
print(f"Objetivo: {objetivo:.2f}%")
print(f"Cumple objetivo: {resultado >= objetivo}")


# ============================================================
# 6. ESCRITURA DEL CSV DE RESULTADOS
# ============================================================

columnas = [
    "kpi",
    "numerador",
    "denominador",
    "resultado",
    "objetivo",
    "cumple"
]

with ruta_salida_csv.open(
    mode="w",
    encoding="utf-8",
    newline=""
) as archivo:

    escritor = csv.DictWriter(
        archivo,
        fieldnames=columnas
    )

    escritor.writeheader()

    escritor.writerow({
        "kpi": nombre_kpi,
        "numerador": numerador,
        "denominador": denominador,
        "resultado": resultado,
        "objetivo": objetivo,
        "cumple": resultado >= objetivo
    })


# ============================================================
# 7. CONVERSIÓN CSV → EXCEL
# ============================================================

df_resultado = pd.read_csv(
    ruta_salida_csv
)

df_resultado.to_excel(
    ruta_salida_excel,
    index=False
)


# ============================================================
# 8. CONFIRMACIÓN
# ============================================================

print("\n=== FICHEROS GENERADOS ===")

print(f"TXT:   {ruta_salida_txt}")
print(f"CSV:   {ruta_salida_csv}")
print(f"Excel: {ruta_salida_excel}")

#prueba