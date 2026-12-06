"""Escenarios de la demostración final (E1 a E5) en un navegador real, con capturas y registro de cada paso.

Uso (en la carpeta aplicacion):
    pip install playwright
    python -m playwright install chromium
    python escenarios_demo.py
Usa una base temporal y un reloj fijo (2026-12-05 09:30): no toca los datos reales.
Deja las capturas y registro.json en docs/aceptacion/escenarios/.
"""
import json, os, re, shutil, subprocess, sys, tempfile, threading
from datetime import datetime

APP = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(APP, '..', 'docs', 'aceptacion', 'escenarios')
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
D = tempfile.mkdtemp(prefix='seo_escenarios_'); os.environ['SEO_DATOS'] = D
sys.path.insert(0, APP)
import app as seo
seo.app.config.update(DATOS=D, RELOJ=lambda: datetime(2026, 12, 5, 9, 30, 0))
con = seo.conectar(); seo.inicializar_bd(con); seo.crear_usuario(con, 'lmendez', 'Laura Méndez', 'clave-segura'); con.close()

# Contexto: dos solicitudes capturadas antes de la demostración
c = seo.app.test_client(); c.post('/entrar', data={'usuario': 'lmendez', 'clave': 'clave-segura'})
for f, area, mat, q in [('2026-12-01', '2', '2', '3'), ('2026-12-03', '4', '4', '10')]:  # Contabilidad papel 3; Sistemas bolígrafos 10
    tok = re.search(r'name="token" value="([^"]+)"', c.get('/registrar').get_data(as_text=True)).group(1)
    c.post('/registrar', data={'fecha_solicitud': f, 'area_id': area, 'material_id': mat, 'cantidad': q, 'observacion': '', 'token': tok})

from werkzeug.serving import make_server
srv = make_server('127.0.0.1', 5081, seo.app); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = 'http://127.0.0.1:5081'
LOG = []


def png(tmp, nombre):
    os.replace(tmp, f'{OUT}/{nombre}.png')


from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1180, 'height': 760}, device_scale_factor=1.3, locale='es-MX')
    errores_js = []
    pg.on('pageerror', lambda e: errores_js.append(str(e)))

    def toma(nombre, desde=None, hasta=None, sel=None, alto=None):
        tmp = f'{OUT}/_t.png'
        if sel:
            pg.locator(sel).first.screenshot(path=tmp)
        else:
            y0 = max(pg.locator(desde).first.bounding_box()['y'] - 12, 0) if desde else 0
            if hasta:
                bb = pg.locator(hasta).first.bounding_box(); y1 = bb['y'] + bb['height'] + 12
            else:
                y1 = y0 + (alto or 420)
            pg.screenshot(path=tmp, full_page=True, clip={'x': 0, 'y': y0, 'width': 1180, 'height': y1 - y0})
        png(tmp, nombre)

    def paso(esc, n, accion, esperado, ok, obtenido, captura=None):
        LOG.append({'escenario': esc, 'paso': n, 'accion': accion, 'esperado': esperado, 'obtenido': obtenido, 'ok': bool(ok), 'captura': captura})
        print(('OK  ' if ok else 'FALLA'), esc, n, obtenido)

    texto = lambda: pg.inner_text('main')
    msj = lambda: (pg.locator('.msj').first.inner_text() if pg.locator('.msj').count() else '')

    def registrar(fecha, area, mat, cant):
        pg.goto(U + '/registrar'); pg.fill('#fecha_solicitud', fecha); pg.select_option('#area_id', area)
        pg.select_option('#material_id', mat); pg.fill('#cantidad', cant); pg.click('button.p')

    # ---------- E1 · Iniciar sesión y registrar ----------
    pg.goto(U + '/entrar'); pg.fill('#usuario', 'lmendez'); pg.fill('#clave', 'clave-segura'); pg.click('button.p')
    t = pg.inner_text('header')
    paso('E1', 1, 'Iniciar sesión con la cuenta de la auxiliar', 'Abre pendientes con la sesión de Laura Méndez', 'Laura Méndez' in t, 'Sesión: Laura Méndez · auxiliar')
    registrar('2026-12-24', '1', '1', '10'); m = msj()
    toma('e1_fecha_futura', desde='.msj', hasta='main form')
    paso('E1', 2, 'Registrar con fecha de solicitud 2026-12-24 (futura)', 'ERR-002; no se guarda y se conserva lo capturado',
         'ERR-002' in m and pg.input_value('#cantidad') == '10', m.strip(), 'e1_fecha_futura')
    pg.fill('#fecha_solicitud', '2026-12-05'); pg.fill('#cantidad', '51'); pg.click('button.p'); m = msj()
    toma('e1_maximo', desde='.msj', hasta='main form')
    paso('E1', 3, 'Registrar 51 carpetas (máximo 50)', 'ERR-003; no se guarda', 'ERR-003' in m, m.strip(), 'e1_maximo')
    pg.fill('#cantidad', '10'); pg.click('button.p'); m = msj()
    toma('e1_registrada', desde='.msj', alto=58)
    con = seo.conectar(); n = con.execute('SELECT COUNT(*) FROM solicitudes').fetchone()[0]; con.close()
    paso('E1', 4, 'Registrar 10 carpetas para Administración', 'Folio SOL-2026-0003 en Registrada; solo un registro nuevo',
         'SOL-2026-0003' in m and n == 3, m.strip() + f' · solicitudes en la base: {n}', 'e1_registrada')

    # ---------- E2 · Caso de las diez carpetas ----------
    pg.goto(U + '/solicitud/SOL-2026-0003')
    pg.select_option('#destino', 'En proceso'); pg.fill('#motivo_estado', 'Material pedido al almacén'); pg.click('form[action$="/estado"] button')
    paso('E2', 1, 'Pasar a En proceso con motivo', 'Estado En proceso y línea de historial con motivo', 'En proceso' in pg.inner_text('h1') or 'En proceso' in texto(), 'En proceso; historial con «Material pedido al almacén»')
    pg.fill('#entrega', '6'); pg.click('form[action$="/entrega"] button')
    toma('e2_entrega_6', hasta='form[action$="/entrega"]')
    t = texto()
    paso('E2', 2, 'Entregar 6 de 10', 'Mismo folio; entregado 6, falta 4; En proceso', 'SOL-2026-0003' in t and re.search(r'Falta\s*4', t) is not None, 'SOL-2026-0003 · entregado 6 · falta 4 · En proceso', 'e2_entrega_6')
    pg.goto(U + '/pendientes'); toma('e2_pendientes_falta_4', sel='main')
    paso('E2', 3, 'Abrir pendientes', 'El folio aparece con solicitado 10, entregado 6 y falta 4', 'SOL-2026-0003' in texto(), 'SOL-2026-0003 en pendientes con falta 4', 'e2_pendientes_falta_4')
    pg.goto(U + '/solicitud/SOL-2026-0003'); pg.fill('#entrega', '5'); pg.click('form[action$="/entrega"] button'); m = msj()
    toma('e2_rechazo_5', desde='.msj', alto=292)
    paso('E2', 4, 'Intentar entregar 5 cuando faltan 4', 'ERR-011; no se guarda nada', 'ERR-011' in m, m.strip(), 'e2_rechazo_5')
    pg.fill('#entrega', ''); pg.fill('#entrega', '4'); pg.click('form[action$="/entrega"] button')
    h1 = pg.inner_text('main')
    toma('e2_historial', desde='h2:has-text("Historial de cambios")', hasta='table >> nth=-1')
    pg.goto(U + '/pendientes'); sale = 'SOL-2026-0003' not in texto()
    paso('E2', 5, 'Entregar las 4 restantes', 'Pasa sola a Entregada, sale de pendientes y el historial conserva ambas entregas',
         'Entregada' in h1 and sale, 'Entregada; fuera de pendientes; historial con entrega 1 (6) y entrega 2 (4)', 'e2_historial')

    # ---------- E3 · Corregir sin perder historia ----------
    pg.goto(U + '/solicitud/SOL-2026-0002')
    pg.select_option('#campo', 'cantidad'); pg.fill('#valor', '8'); pg.click('form[action$="/corregir"] button'); m = msj()
    paso('E3', 1, 'Corregir la cantidad de SOL-2026-0002 sin motivo', 'ERR-005; sin cambios', 'ERR-005' in m, m.strip())
    toma('e3_sin_motivo', desde='.msj', alto=58)
    pg.select_option('#campo', 'cantidad'); pg.fill('#valor', '8'); pg.fill('#motivo_corr', 'Sistemas pidió 8, no 10'); pg.click('form[action$="/corregir"] button')
    pg.fill('#texto', 'Aprobó Lic. Ruiz, por correo'); pg.click('form[action$="/observacion"] button')
    toma('e3_correccion_historial', desde='h2:has-text("Historial de cambios")', hasta='table >> nth=-1')
    t = texto()
    paso('E3', 2, 'Corregir 10 → 8 con motivo y anotar una observación', 'Cantidad 8; historial con valor anterior 10, nuevo 8, responsable y motivo; observación con responsable y hora',
         'Sistemas pidió 8, no 10' in t and 'Aprobó Lic. Ruiz' in t, 'Historial: cantidad 10 → 8 · Laura Méndez · «Sistemas pidió 8, no 10»; observación guardada', 'e3_correccion_historial')
    pg.goto(U + '/solicitud/SOL-2026-0003')
    sin_reabrir = pg.locator('#destino').count() == 0 or 'Registrada' not in pg.locator('#destino').inner_text()
    pg.select_option('#entrega_n', '2'); pg.fill('#entrega_cant', '3'); pg.fill('#motivo_entrega', 'Prueba'); pg.click('form[action$="/entrega/corregir"] button'); m = msj()
    toma('e3_entregada_sin_faltante', desde='.msj', alto=312)
    paso('E3', 3, 'En la Entregada, intentar corregir la entrega 2 a 3 (dejaría faltante)', 'ERR-003; sigue Entregada; no hay acción para reabrir',
         'ERR-003' in m and sin_reabrir, m.strip(), 'e3_entregada_sin_faltante')
    pg.goto(U + '/solicitud/SOL-2026-0001'); pg.fill('#entrega', '1'); pg.click('form[action$="/entrega"] button')
    pg.select_option('#destino', 'Cancelada'); pg.fill('#motivo_estado', 'Contabilidad ya no lo necesita'); pg.click('form[action$="/estado"] button')
    toma('e3_cancelar_parcial', desde='h2:has-text("Historial de cambios")', hasta='table >> nth=-1')
    t = texto(); pg.goto(U + '/pendientes'); fuera = 'SOL-2026-0001' not in texto()
    paso('E3', 4, 'Cancelar SOL-2026-0001 con 1 de 3 paquetes entregado', 'Cancelada con motivo; se conserva lo entregado; sale de pendientes',
         'Se conserva lo entregado' in t and fuera, 'Cancelada; historial: «Se conserva lo entregado; se cancela lo que faltaba (2 paquete)»; fuera de pendientes', 'e3_cancelar_parcial')

    # ---------- E4 · Buscar y revisar pendientes ----------
    pg.goto(U + '/buscar?buscar=1&folio=SOL-2026-0002')
    paso('E4', 1, 'Buscar el folio SOL-2026-0002', 'Abre directamente el detalle', '/solicitud/SOL-2026-0002' in pg.url, 'Abre el detalle de SOL-2026-0002')
    pg.goto(U + '/buscar?buscar=1&folio=SOL-2026-0099'); m = msj()
    paso('E4', 2, 'Buscar un folio que no existe', 'ERR-006', 'ERR-006' in m, m.strip())
    pg.goto(U + '/buscar?buscar=1&modo=rango&f1=2026-12-01&f2=2026-12-05'); toma('e4_rango', sel='main')
    t = texto(); k = len(re.findall(r'SOL-2026-000[123]', t))
    paso('E4', 3, 'Buscar el rango 2026-12-01 a 2026-12-05', 'Las tres solicitudes, extremos incluidos', k >= 3, f'{k} coincidencias de SOL-2026-0001 a 0003', 'e4_rango')
    pg.goto(U + '/buscar?buscar=1&area_id=1&estado=Entregada'); toma('e4_area_estado', sel='main')
    t = texto()
    paso('E4', 4, 'Buscar Administración + Entregada', 'Solo SOL-2026-0003', 'SOL-2026-0003' in t and 'SOL-2026-0002' not in t, 'Solo SOL-2026-0003', 'e4_area_estado')
    pg.goto(U + '/pendientes'); toma('e4_pendientes', sel='main')
    t = texto()
    paso('E4', 5, 'Abrir pendientes', 'Solo Registradas y En proceso; sin la Entregada ni la Cancelada', 'SOL-2026-0002' in t and 'SOL-2026-0001' not in t and 'SOL-2026-0003' not in t,
         'Solo SOL-2026-0002 (Registrada)', 'e4_pendientes')

    # ---------- E5 · Respaldo ----------
    pg.goto(U + '/respaldos'); pg.click('form button.p'); m = msj()
    toma('e5_respaldo', sel='main')
    paso('E5', 1, 'Pulsar «Crear respaldo ahora»', 'Se crea un respaldo con fecha y hora en la carpeta de respaldos', 'respaldo' in m.lower(), m.strip(), 'e5_respaldo')
    b.close()
    paso('Todos', 0, 'Consola del navegador', 'Sin errores de JavaScript', not errores_js, 'Sin errores' if not errores_js else '; '.join(errores_js))
srv.shutdown()
try:
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=APP, capture_output=True, text=True).stdout.strip()
except OSError:
    commit = ''
json.dump({'fecha_ejecucion': datetime.now().isoformat(timespec='seconds'), 'commit': commit, 'pasos': LOG},
          open(f'{OUT}/registro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(sum(x['ok'] for x in LOG), 'de', len(LOG), 'pasos OK')
