"""REN-002: mide la búsqueda y la lista de pendientes con 10 000 solicitudes en esta computadora.

Uso (en la carpeta aplicacion):  python medir_rendimiento.py
Trabaja en una carpeta temporal: no toca C:\\SolicitudesEnOrden ni sus respaldos.
"""
import os, sys, time, shutil, statistics, random, tempfile, platform
from datetime import datetime, date, timedelta

D = tempfile.mkdtemp(prefix="seo_rendimiento_")
os.environ["SEO_DATOS"] = D
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import app as seo

seo.app.config.update(DATOS=D, RELOJ=lambda: datetime(2026, 11, 26, 9, 0, 0), TESTING=True)
con = seo.conectar(); seo.inicializar_bd(con); seo.crear_usuario(con, "lmendez", "Laura Méndez", "x")
print("Creando 10 000 solicitudes de prueba...")
random.seed(7); con.execute("BEGIN")
for i in range(1, 10001):
    f = (date(2026, 1, 1) + timedelta(days=random.randint(0, 329))).isoformat()
    con.execute("INSERT INTO solicitudes(folio,fecha_solicitud,captura,area_id,material_id,cantidad_c,maximo_aplicado_c,estado,registro_usuario_id)"
                " VALUES (?,?,?,?,?,?,?,?,1)",
                (f"SOL-2026-{i:04d}" if i < 10000 else "SOL-2026-10000", f, f + " 09:00:00", random.randint(1, 7),
                 random.randint(1, 9), 100 * random.randint(1, 5), 5000,
                 random.choice(["Registrada", "En proceso", "Entregada", "Cancelada"])))
con.execute("INSERT INTO folios VALUES (2026, 10000)"); con.execute("COMMIT")
pendientes = con.execute("SELECT COUNT(*) FROM solicitudes WHERE estado IN ('Registrada','En proceso')").fetchone()[0]
con.close()

c = seo.app.test_client(); c.post("/entrar", data={"usuario": "lmendez", "clave": "x"})


def medir(url, n=20):
    t = []
    for _ in range(n):
        a = time.perf_counter(); r = c.get(url, follow_redirects=True); t.append(time.perf_counter() - a)
        assert r.status_code == 200, (url, r.status_code)
    return statistics.median(t), max(t)


print(f"\nREN-002 · {datetime.now():%Y-%m-%d %H:%M} · {platform.system()} {platform.release()} · Python {platform.python_version()} · {os.cpu_count()} CPU")
print("10 000 solicitudes; 20 repeticiones por consulta; meta: 2 s o menos\n")
print(f"{'Consulta':<44}{'Mediana':>10}{'Peor caso':>12}")
todo_bien = True
for nombre, url in [("Folio exacto (SOL-2026-7341)", "/buscar?buscar=1&folio=SOL-2026-7341"),
                    ("Rango de un mes + área", "/buscar?buscar=1&modo=rango&f1=2026-10-01&f2=2026-10-31&area_id=3"),
                    ("Sin criterios, página 1", "/buscar?buscar=1"),
                    (f"Lista de pendientes completa ({pendientes})", "/pendientes")]:
    m, x = medir(url)
    todo_bien &= m <= 2
    print(f"{nombre:<44}{m * 1000:>7.0f} ms{x * 1000:>9.0f} ms")
print("\nResultado:", "CUMPLE (mediana de 2 s o menos en todas)" if todo_bien else "NO CUMPLE")
shutil.rmtree(D, ignore_errors=True)
if os.name == "nt":
    input("\nPresione Enter para cerrar...")
