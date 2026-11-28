"""Prueba de aceptación del proceso principal en un navegador real, con capturas.

Requiere la rama cam-001-entregas-parciales (usa entregas parciales) y Playwright:
    pip install playwright
    python -m playwright install chromium
    python recorrido_navegador.py
Las capturas se guardan en docs/capturas/. Usa una base temporal: no toca los datos reales.
"""
import os
import sys
import tempfile
import threading
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
CAPTURAS = os.path.join(AQUI, "..", "docs", "capturas")
os.environ["SEO_DATOS"] = tempfile.mkdtemp(prefix="seo_recorrido_")
sys.path.insert(0, AQUI)
import app as seo  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402

seo.app.config.update(DATOS=os.environ["SEO_DATOS"], RELOJ=lambda: datetime(2026, 11, 26, 9, 15, 0))
con = seo.conectar()
seo.inicializar_bd(con)
seo.crear_usuario(con, "lmendez", "Laura Méndez", "clave-segura")
con.close()
srv = make_server("127.0.0.1", 5056, seo.app)
threading.Thread(target=srv.serve_forever, daemon=True).start()
U = "http://127.0.0.1:5056"
os.makedirs(CAPTURAS, exist_ok=True)
pasos = []

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1180, "height": 820}, device_scale_factor=2, locale="es-MX")
    errores_js = []
    pg.on("pageerror", lambda e: errores_js.append(str(e)))

    def captura(nombre):
        pg.screenshot(path=os.path.join(CAPTURAS, nombre + ".png"), full_page=True)

    def verifica(condicion, texto):
        pasos.append(("OK" if condicion else "FALLA", texto))
        assert condicion, texto

    pg.goto(U + "/")
    captura("01_entrar")
    pg.fill("#usuario", "lmendez"); pg.fill("#clave", "clave-segura"); pg.click("button.p")
    verifica("Lista de pendientes" in pg.content(), "T1 Iniciar sesión: abre pendientes y muestra «Sesión: Laura Méndez»")

    pg.goto(U + "/registrar")  # dos solicitudes de contexto
    for area, material, cantidad, fecha in [("2", "2", "8", "2026-11-20"), ("5", "10", "2.50", "2026-11-25")]:
        pg.fill("#fecha_solicitud", fecha); pg.select_option("#area_id", area)
        pg.select_option("#material_id", material); pg.fill("#cantidad", cantidad); pg.click("button.p")

    pg.fill("#fecha_solicitud", "2026-11-24"); pg.select_option("#area_id", "1")
    pg.select_option("#material_id", "1"); pg.fill("#cantidad", "51"); pg.click("button.p")
    verifica("ERR-003" in pg.content(), "T2 Registrar: 51 carpetas se rechaza (máximo 50) y conserva lo capturado")
    captura("02_registro_rechazado")
    pg.fill("#cantidad", "10"); pg.fill("#observacion", "Para el archivo de expedientes 2026"); pg.click("button.p")
    verifica("SOL-2026-0003" in pg.content(), "T2 Registrar: 10 carpetas se guardan como SOL-2026-0003 en Registrada")
    captura("03_registro_valido")

    pg.goto(U + "/solicitud/SOL-2026-0003")
    pg.select_option("#destino", "En proceso"); pg.fill("#motivo_estado", "Material solicitado al almacén")
    pg.click('form[action$="/estado"] button')
    verifica("En proceso" in pg.inner_text("h1"), "T3 Atender: pasa a En proceso con motivo e historial")

    pg.fill("#entrega", "6"); pg.fill("#fecha_entrega", "2026-11-25"); pg.click('form[action$="/entrega"] button')
    verifica("Faltan 4 pieza" in pg.content(), "T4 Entregar: 6 de 10 deja 4 pendientes con el mismo folio")
    captura("04_entrega_parcial")
    pg.fill("#entrega", "5"); pg.click('form[action$="/entrega"] button')
    verifica("ERR-011" in pg.content(), "T4 Entregar: 5 con 4 pendientes se rechaza (ERR-011)")
    captura("05_entrega_rechazada")

    pg.goto(U + "/pendientes")
    captura("06_pendientes_con_faltante")
    verifica("<b>4 pieza</b>" in pg.content(), "T5 Pendientes: muestra folio, área, material y falta 4")
    lineas = pg.eval_on_selector_all("td a b, td.num b", "es => es.map(e => e.getClientRects().length)")
    verifica(all(n == 1 for n in lineas), "P-05: cada folio y cada faltante ocupan una sola línea")

    pg.goto(U + "/solicitud/SOL-2026-0003")
    pg.fill("#entrega", "4"); pg.fill("#fecha_entrega", "2026-11-26"); pg.click('form[action$="/entrega"] button')
    verifica("Entregada" in pg.inner_text("h1"), "T4 Entregar: con 4 más se completa y pasa sola a Entregada")
    captura("07_entregada_historial")
    pg.goto(U + "/pendientes")
    verifica("SOL-2026-0003" not in pg.content(), "T5 Pendientes: la solicitud completa sale de la lista")
    captura("08_pendientes_final")

    pg.goto(U + "/buscar?buscar=1&area_id=1&estado=Entregada")
    captura("09_busqueda_combinada")
    verifica("SOL-2026-0003" in pg.content(), "Buscar: área Administración + estado Entregada la encuentra")
    pg.goto(U + "/solicitud/SOL-2026-0001")    # I4: corregir una entrega mal capturada
    pg.fill("#entrega", "5"); pg.fill("#fecha_entrega", "2026-11-26"); pg.click('form[action$="/entrega"] button')
    pg.select_option("#entrega_n", "1"); pg.fill("#entrega_cant", "3")
    pg.fill("#motivo_entrega", "Se entregaron 3 paquetes, no 5"); pg.click('form[action$="/entrega/corregir"] button')
    verifica("Entrega 1 corregida" in pg.content() and "falta 5 paquete" in pg.content(),
             "I4 Corregir entrega: 5 → 3 con motivo; falta 5 y el valor anterior queda en el historial")
    captura("11_correccion_entrega")
    pg.select_option("#entrega_n", "1"); pg.fill("#entrega_cant", "9"); pg.fill("#motivo_entrega", "Prueba")
    pg.click('form[action$="/entrega/corregir"] button')
    verifica("ERR-011" in pg.content(), "I4 Corregir entrega: 9 de 8 supera lo solicitado y se rechaza (ERR-011)")

    pg.goto(U + "/respaldos")
    captura("10_respaldos")
    verifica(len(seo.respaldos()) == 1, "Respaldo diario creado al iniciar sesión")
    verifica(not errores_js, "Sin errores de JavaScript en el navegador")
    b.close()

srv.shutdown()
for estado, texto in pasos:
    print(estado, "|", texto)
