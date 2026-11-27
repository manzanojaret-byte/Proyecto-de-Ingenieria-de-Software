"""RF-001 Registrar solicitud: CA-001 a CA-004, CA-016 y RN-011."""
import sqlite3

import app as seo
from conftest import filas, registrar, token


def test_ca001_registro_valido(cliente, reloj):
    html = registrar(cliente, cantidad="10")
    assert "SOL-2026-0001" in html
    (s,) = filas("SELECT * FROM solicitudes")
    assert (s["folio"], s["estado"], s["cantidad_c"]) == ("SOL-2026-0001", "Registrada", 1000)
    assert s["captura"] == "2026-11-02 10:00:00"          # la genera el sistema
    assert s["fecha_solicitud"] == "2026-10-30"           # se guarda aparte


def test_ca002_datos_incorrectos_no_guardan(cliente):
    casos = [
        ({"area": ""}, "ERR-001"),
        ({"cantidad": "0"}, "ERR-003"),
        ({"cantidad": "-3"}, "ERR-003"),
        ({"material": "3", "cantidad": "2.5"}, "ERR-003"),   # folders por paquete: solo enteros
        ({"cantidad": "51"}, "ERR-003"),                     # máximo de carpetas: 50
        ({"fecha": "2027-01-01"}, "ERR-002"),                # fecha futura
        ({"cantidad": ""}, "ERR-001"),
    ]
    for cambios, codigo in casos:
        html = registrar(cliente, **cambios)
        assert codigo in html, cambios
    assert filas("SELECT COUNT(*) FROM solicitudes")[0][0] == 0


def test_ca002_conserva_lo_capturado(cliente):
    html = registrar(cliente, cantidad="51", obs="Para el cierre de mes")
    assert 'value="51"' in html and "Para el cierre de mes" in html


def test_ca002_maximo_inclusivo_y_litros(cliente):
    registrar(cliente, cantidad="50")                    # igual al máximo: válido
    registrar(cliente, material="10", cantidad="2.50")   # litro con 2 decimales
    assert "ERR-003" in registrar(cliente, material="10", cantidad="2.555")
    assert [r["cantidad_c"] for r in filas("SELECT cantidad_c FROM solicitudes")] == [5000, 250]


def test_ca003_folio_consecutivo_y_anual(cliente, reloj):
    registrar(cliente)
    registrar(cliente)
    reloj.poner("2027-01-02 09:00:00")
    registrar(cliente, fecha="2026-12-30")               # la fecha de solicitud no cambia el año
    assert [r["folio"] for r in filas("SELECT folio FROM solicitudes ORDER BY id")] == [
        "SOL-2026-0001", "SOL-2026-0002", "SOL-2027-0001"]


def test_ca004_doble_envio_no_duplica(cliente):
    t = token(cliente, "/registrar")
    datos = {"fecha_solicitud": "2026-10-30", "area_id": "1", "material_id": "1",
             "cantidad": "10", "token": t}
    cliente.post("/registrar", data=datos)
    html = cliente.post("/registrar", data=datos, follow_redirects=True).get_data(as_text=True)
    assert "no se registró dos veces" in html
    assert filas("SELECT COUNT(*) FROM solicitudes")[0][0] == 1


def test_ca004_fallo_al_guardar_no_deja_nada(cliente, monkeypatch):
    original = seo.anotar

    def falla(*a, **k):
        raise sqlite3.OperationalError("disco lleno")
    monkeypatch.setattr(seo, "anotar", falla)
    assert "ERR-008" in registrar(cliente)
    assert filas("SELECT COUNT(*) FROM solicitudes")[0][0] == 0
    monkeypatch.setattr(seo, "anotar", original)
    registrar(cliente)
    assert filas("SELECT folio FROM solicitudes")[0][0] == "SOL-2026-0001"   # el folio no se consumió


def test_ca016_sin_sesion_no_registra(anonimo):
    r = anonimo.post("/registrar", data={"area_id": "1"}, follow_redirects=True)
    assert "ERR-010" in r.get_data(as_text=True)
    assert filas("SELECT COUNT(*) FROM solicitudes")[0][0] == 0


def test_ca016_responsable_desde_la_sesion(cliente):
    registrar(cliente)
    assert filas("SELECT responsable FROM historial")[0][0] == "Laura Méndez"


def test_rn011_guarda_la_regla_vigente(cliente):
    registrar(cliente, cantidad="40")
    assert filas("SELECT maximo_aplicado_c FROM solicitudes")[0][0] == 5000
