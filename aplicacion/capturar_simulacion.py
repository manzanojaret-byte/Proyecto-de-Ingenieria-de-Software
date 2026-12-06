"""Captura las pantallas reales que usa la simulación de la demostración en la presentación.

Uso (en la carpeta aplicacion):
    python capturar_simulacion.py
Sigue el guion de E1 a E4 de escenarios_demo.py en un navegador real, con una base temporal
y un reloj fijo (2026-12-05 09:30), y guarda el HTML y la dirección de cada pantalla en
docs/presentacion/simulacion_pantallas.json. No toca los datos reales.
"""
import json, os, re, subprocess, sys, tempfile, threading
from datetime import datetime

APP = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(APP, '..', 'docs', 'presentacion', 'simulacion_pantallas.json')
D = tempfile.mkdtemp(prefix='seo_simulacion_'); os.environ['SEO_DATOS'] = D
sys.path.insert(0, APP)
import app as seo
seo.app.config.update(DATOS=D, RELOJ=lambda: datetime(2026, 12, 5, 9, 30, 0))
con = seo.conectar(); seo.inicializar_bd(con); seo.crear_usuario(con, 'lmendez', 'Laura Méndez', 'clave-segura'); con.close()

# Contexto: las mismas dos solicitudes previas de escenarios_demo.py
c = seo.app.test_client(); c.post('/entrar', data={'usuario': 'lmendez', 'clave': 'clave-segura'})
for f, area, mat, q in [('2026-12-01', '2', '2', '3'), ('2026-12-03', '4', '4', '10')]:
    tok = re.search(r'name="token" value="([^"]+)"', c.get('/registrar').get_data(as_text=True)).group(1)
    c.post('/registrar', data={'fecha_solicitud': f, 'area_id': area, 'material_id': mat, 'cantidad': q, 'observacion': '', 'token': tok})

from werkzeug.serving import make_server
srv = make_server('127.0.0.1', 5082, seo.app); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = 'http://127.0.0.1:5082'
P = {}

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1100, 'height': 760}, locale='es-MX')

    def guarda(clave):
        html = pg.evaluate("document.querySelector('.w').outerHTML")
        html = re.sub(r'\sonclick="[^"]*"', '', html)
        html = re.sub(r'name="token" value="[^"]*"', 'name="token" value=""', html)
        P[clave] = {'url': pg.url.replace(U, ''), 'html': html}
        print(clave, P[clave]['url'], len(html))

    # E1 · Iniciar sesión y registrar
    pg.goto(U + '/entrar'); guarda('entrar')
    pg.fill('#usuario', 'lmendez'); pg.fill('#clave', 'clave-segura'); pg.click('button.p'); guarda('pendientes_inicio')
    pg.goto(U + '/registrar'); guarda('registrar')
    pg.fill('#fecha_solicitud', '2026-12-05'); pg.select_option('#area_id', '1'); pg.select_option('#material_id', '1')
    pg.fill('#cantidad', '51'); pg.click('button.p'); guarda('registrar_51')
    pg.fill('#cantidad', '10'); pg.click('button.p'); guarda('registrar_ok')

    # E2 · Entregar por partes
    pg.goto(U + '/solicitud/SOL-2026-0003'); guarda('s3')
    pg.select_option('#destino', 'En proceso'); pg.fill('#motivo_estado', 'Material pedido al almacén')
    pg.click('form[action$="/estado"] button'); guarda('s3_en_proceso')
    pg.fill('#entrega', '6'); pg.click('form[action$="/entrega"] button'); guarda('s3_entrega_6')
    pg.fill('#entrega', '5'); pg.click('form[action$="/entrega"] button'); guarda('s3_entrega_5')
    pg.fill('#entrega', '4'); pg.click('form[action$="/entrega"] button'); guarda('s3_entregada')
    pg.goto(U + '/pendientes'); guarda('pendientes_sin_s3')

    # E3 · Corregir sin perder nada
    pg.goto(U + '/solicitud/SOL-2026-0002'); guarda('s2')
    pg.select_option('#campo', 'cantidad'); pg.fill('#valor', '8'); pg.click('form[action$="/corregir"] button'); guarda('s2_sin_motivo')
    pg.select_option('#campo', 'cantidad'); pg.fill('#valor', '8'); pg.fill('#motivo_corr', 'Sistemas pidió 8, no 10')
    pg.click('form[action$="/corregir"] button'); guarda('s2_corregida')

    # E4 · Buscar y revisar pendientes
    pg.goto(U + '/buscar'); guarda('buscar')
    pg.fill('#folio', 'SOL-2026-0002'); pg.click('button.p'); guarda('buscar_folio')
    pg.goto(U + '/buscar'); pg.select_option('#modo', 'rango'); pg.fill('#f1', '2026-12-01'); pg.fill('#f2', '2026-12-05')
    pg.click('button.p'); guarda('buscar_rango')
    pg.goto(U + '/pendientes'); guarda('pendientes_final')
    b.close()
srv.shutdown()

commit = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=APP, capture_output=True, text=True).stdout.strip()
css = open(os.path.join(APP, 'static', 'estilo.css'), encoding='utf-8').read()
json.dump({'capturado': datetime.now().isoformat(timespec='seconds'), 'commit': commit, 'css': css, 'pantallas': P},
          open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(P), 'pantallas en', os.path.normpath(SALIDA))
