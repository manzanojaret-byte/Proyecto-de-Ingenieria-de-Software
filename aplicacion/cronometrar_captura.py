"""Métrica 2 (PEN-016): guarda el tiempo de cada captura y calcula la mediana. Meta: mediana de 60 s o menos.

Uso (en la carpeta aplicacion):  python cronometrar_captura.py
Cada captura va desde abrir el formulario de registro hasta ver el folio en pantalla.
Se guarda un CSV con los 20 tiempos individuales como evidencia.
"""
import csv, os, statistics, time
from datetime import datetime

N = 20
print(__doc__)
modo = input("¿Cómo va a medir?\n  1) Con un cronómetro (celular) y aquí escribo cada tiempo\n  2) Con esta ventana: Enter al abrir el formulario y Enter al ver el folio\nOpción [1]: ").strip() or "1"
filas = []
for i in range(1, N + 1):
    while True:
        if modo == "2":
            input(f"\nCaptura {i} de {N}: presione Enter al abrir el formulario...")
            a = time.perf_counter(); inicio = datetime.now()
            input("  ...y Enter cuando vea el folio.")
            seg = round(time.perf_counter() - a, 1)
        else:
            t = input(f"Captura {i} de {N}, segundos (ejemplo 21.4): ").strip().replace(",", ".")
            try:
                seg = float(t); inicio = datetime.now()
            except ValueError:
                print("  Escriba solo el número de segundos."); continue
        if seg <= 0:
            print("  El tiempo debe ser mayor que cero."); continue
        filas.append((i, inicio.strftime("%Y-%m-%d %H:%M:%S"), seg)); break

t = [f[2] for f in filas]
med = statistics.median(t)
nombre = f"tiempos_captura_{datetime.now():%Y-%m-%d_%H%M}.csv"
with open(nombre, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["captura", "registrado", "segundos"]); w.writerows(filas)
print(f"\nTiempos (s): {', '.join(str(x) for x in t)}")
print(f"Mediana: {med:.1f} s · mínimo {min(t):.1f} s · máximo {max(t):.1f} s · promedio {statistics.mean(t):.1f} s")
print("Resultado:", "CUMPLE (mediana de 60 s o menos)" if med <= 60 else "NO CUMPLE")
print(f"Guardado en {os.path.abspath(nombre)}")
if os.name == "nt":
    input("\nPresione Enter para cerrar...")
