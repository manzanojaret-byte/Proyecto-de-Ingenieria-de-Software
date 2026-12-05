"""Métrica 2 (PEN-016): mediana de 20 capturas completas y, aparte, lo que tarda el sistema en guardar.

Uso (en la carpeta aplicacion):  python cronometrar_captura.py
1) Captura completa: desde abrir «Registrar» hasta ver el folio. La mide una persona (meta: mediana de 60 s o menos).
2) Sistema: desde que se pulsa Guardar hasta que el servidor responde con el folio. La mide este script
   con 20 registros en una carpeta temporal, sin tocar C:\\SolicitudesEnOrden.
Se guarda un CSV con los 40 tiempos como evidencia.
"""
import csv, os, re, statistics, sys, tempfile, shutil, time, platform
from datetime import datetime

N = 20
print(__doc__)
modo = input("¿Cómo va a medir la captura completa?\n  1) Con un cronómetro (celular) y aquí escribo cada tiempo\n  2) Con esta ventana: Enter al abrir el formulario y Enter al ver el folio\nOpción [1]: ").strip() or "1"
filas = []
for i in range(1, N + 1):
    while True:
        if modo == "2":
            input(f"\nCaptura {i} de {N}: presione Enter al abrir el formulario...")
            a = time.perf_counter()
            input("  ...y Enter cuando vea el folio.")
            seg = round(time.perf_counter() - a, 1)
        else:
            t = input(f"Captura {i} de {N}, segundos (ejemplo 21.4): ").strip().replace(",", ".")
            try:
                seg = float(t)
            except ValueError:
                print("  Escriba solo el número de segundos."); continue
        if seg <= 0:
            print("  El tiempo debe ser mayor que cero."); continue
        filas.append(("captura completa", i, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), seg)); break

# 2) Tiempo del sistema al guardar: 20 registros reales con el mismo código, en una carpeta temporal
print("\nMidiendo lo que tarda el sistema en guardar (20 registros en una carpeta temporal)...")
D = tempfile.mkdtemp(prefix="seo_guardar_")
os.environ["SEO_DATOS"] = D
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import app as seo
seo.app.config.update(DATOS=D, TESTING=True)
con = seo.conectar(); seo.inicializar_bd(con); seo.crear_usuario(con, "prueba", "Prueba", "x"); con.close()
c = seo.app.test_client(); c.post("/entrar", data={"usuario": "prueba", "clave": "x"})
sistema = []
for i in range(1, N + 1):
    tok = re.search(r'name="token" value="([^"]+)"', c.get("/registrar").get_data(as_text=True)).group(1)
    datos = {"fecha_solicitud": datetime.now().date().isoformat(), "area_id": str((i - 1) % 7 + 1),
             "material_id": str((i - 1) % 9 + 1), "cantidad": str(i % 5 + 1), "observacion": "", "token": tok}
    a = time.perf_counter(); r = c.post("/registrar", data=datos, follow_redirects=True); s = time.perf_counter() - a
    assert r.status_code == 200 and "SOL-" in r.get_data(as_text=True), "El registro de prueba no devolvió un folio"
    sistema.append(s); filas.append(("sistema al guardar", i, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), round(s, 4)))
shutil.rmtree(D, ignore_errors=True)

t = [f[3] for f in filas if f[0] == "captura completa"]
med = statistics.median(t)
nombre = f"tiempos_captura_{datetime.now():%Y-%m-%d_%H%M}.csv"
with open(nombre, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["medicion", "n", "registrado", "segundos"]); w.writerows(filas)
print(f"\n{datetime.now():%Y-%m-%d %H:%M} · {platform.system()} {platform.release()} · Python {platform.python_version()}")
print(f"\n1) Captura completa, de abrir «Registrar» a ver el folio ({N} capturas)")
print(f"   Tiempos (s): {', '.join(str(x) for x in t)}")
print(f"   Mediana: {med:.1f} s · mínimo {min(t):.1f} s · máximo {max(t):.1f} s · promedio {statistics.mean(t):.1f} s")
print("   Meta: mediana de 60 s o menos ->", "CUMPLE" if med <= 60 else "NO CUMPLE")
print(f"\n2) Sistema, de pulsar Guardar a responder con el folio ({N} registros)")
print(f"   Mediana: {statistics.median(sistema) * 1000:.0f} ms · máximo {max(sistema) * 1000:.0f} ms")
print(f"\nGuardado en {os.path.abspath(nombre)}")
if os.name == "nt":
    input("\nPresione Enter para cerrar...")
