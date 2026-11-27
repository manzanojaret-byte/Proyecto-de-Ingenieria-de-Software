"""Configuración común: base temporal, reloj fijo y sesión iniciada de la auxiliar."""
import os
import re
import sys
import tempfile
from datetime import datetime

os.environ.setdefault("SEO_DATOS", tempfile.mkdtemp())
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

import app as seo  # noqa: E402


class Reloj:
    """Reloj inyectable: las pruebas fijan la fecha (reloj de prueba 2026-11-02)."""

    def __init__(self):
        self.t = datetime(2026, 11, 2, 10, 0, 0)

    def __call__(self):
        return self.t

    def poner(self, texto):
        self.t = datetime.fromisoformat(texto)


@pytest.fixture
def reloj():
    return Reloj()


@pytest.fixture
def anonimo(tmp_path, reloj):
    seo.app.config.update(DATOS=str(tmp_path), RELOJ=reloj, TESTING=True)
    con = seo.conectar()
    seo.inicializar_bd(con)
    seo.crear_usuario(con, "lmendez", "Laura Méndez", "clave-segura")
    con.close()
    return seo.app.test_client()


@pytest.fixture
def cliente(anonimo):
    anonimo.post("/entrar", data={"usuario": "lmendez", "clave": "clave-segura"})
    return anonimo


def token(c, url):
    html = c.get(url).get_data(as_text=True)
    return re.search(r'name="token" value="([^"]+)"', html).group(1)


def filas(sql, *args):
    con = seo.conectar()
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


# Materiales por id: 1 Carpetas (pieza, 50), 3 Folders (paquete, 10), 10 Pegamento (litro, 5.00)
def registrar(c, area="1", material="1", cantidad="10", fecha="2026-10-30", obs=""):
    datos = {"fecha_solicitud": fecha, "area_id": area, "material_id": material,
             "cantidad": cantidad, "observacion": obs, "token": token(c, "/registrar")}
    return c.post("/registrar", data=datos, follow_redirects=True).get_data(as_text=True)
