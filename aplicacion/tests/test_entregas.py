"""CAM-001 entregas parciales (autorizado el 27 nov): CA-018 a CA-023, RN-016 a RN-019."""
import sqlite3

import pytest

import app as seo
from conftest import filas, registrar, token
from test_estados import estado, estado_de


def entregar(c, cantidad, fecha="2026-11-02", folio="SOL-2026-0001"):
    url = f"/solicitud/{folio}"
    datos = {"cantidad": cantidad, "fecha_entrega": fecha, "token": token(c, url),
             "version": str(filas("SELECT version FROM solicitudes WHERE folio = ?", folio)[0][0])}
    return c.post(url + "/entrega", data=datos, follow_redirects=True).get_data(as_text=True)


def falta(folio="SOL-2026-0001"):
    s = filas("SELECT id, cantidad_c FROM solicitudes WHERE folio = ?", folio)[0]
    return s["cantidad_c"] - seo.conectar().execute(
        "SELECT COALESCE(SUM(cantidad_c),0) FROM entregas WHERE solicitud_id = ?", (s["id"],)).fetchone()[0]


def test_ca018_entrega_parcial_conserva_el_folio(cliente):
    registrar(cliente, cantidad="10", fecha="2026-10-30")
    html = entregar(cliente, "6", "2026-11-01")
    assert "Faltan 4 pieza bajo el mismo folio" in html
    assert falta() == 400 and estado_de("SOL-2026-0001") == "En proceso"
    assert filas("SELECT COUNT(*) FROM solicitudes")[0][0] == 1          # mismo folio, sin duplicar
    pend = cliente.get("/pendientes").get_data(as_text=True)
    assert "SOL-2026-0001" in pend and "<b>4 pieza</b>" in pend          # cantidad que falta


def test_ca019_entrega_mayor_que_lo_pendiente(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6")
    assert "ERR-011" in entregar(cliente, "5")
    assert falta() == 400 and filas("SELECT COUNT(*) FROM entregas")[0][0] == 1


def test_ca020_completar_pasa_a_entregada_y_sale_de_pendientes(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6", "2026-11-01")
    html = entregar(cliente, "4", "2026-11-02")
    assert "pasó a Entregada" in html and estado_de("SOL-2026-0001") == "Entregada"
    assert "SOL-2026-0001" not in cliente.get("/pendientes").get_data(as_text=True)
    assert "ERR-004" in entregar(cliente, "1")                           # ya no admite entregas


def test_ca021_historial_muestra_ambas_entregas(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6", "2026-11-01")
    entregar(cliente, "4", "2026-11-02")
    ents = filas("SELECT cantidad_c, fecha_entrega, responsable FROM entregas ORDER BY id")
    assert [tuple(e) for e in ents] == [(600, "2026-11-01", "Laura Méndez"),
                                        (400, "2026-11-02", "Laura Méndez")]
    h = [r["nuevo"] for r in filas("SELECT nuevo FROM historial WHERE campo = 'Entrega' ORDER BY id")]
    assert h == ["Entregado 6 pieza; falta 4 pieza", "Entregado 10 pieza; falta 0 pieza"]
    detalle = cliente.get("/solicitud/SOL-2026-0001").get_data(as_text=True)
    assert "2026-11-01" in detalle and "2026-11-02" in detalle


def test_ca022_fecha_de_entrega_invalida(cliente):
    registrar(cliente, cantidad="10", fecha="2026-10-30")
    assert "ERR-012" in entregar(cliente, "2", "2026-11-03")             # futura
    assert "ERR-012" in entregar(cliente, "2", "2026-10-29")             # anterior a la solicitud
    assert filas("SELECT COUNT(*) FROM entregas")[0][0] == 0


def test_entrega_respeta_la_unidad(cliente):
    registrar(cliente, material="3", cantidad="4")                       # folders por paquete
    assert "ERR-003" in entregar(cliente, "1.5")
    registrar(cliente, material="10", cantidad="2.50")                   # litros
    entregar(cliente, "1.25", folio="SOL-2026-0002")
    assert falta("SOL-2026-0002") == 125


def test_cancelar_con_entrega_parcial(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6")
    estado(cliente, "SOL-2026-0001", "Cancelada", "Ya no se necesita el resto")
    assert estado_de("SOL-2026-0001") == "Cancelada"
    assert filas("SELECT SUM(cantidad_c) FROM entregas")[0][0] == 600     # lo entregado se conserva
    assert "SOL-2026-0001" not in cliente.get("/pendientes").get_data(as_text=True)
    h = filas("SELECT nuevo, motivo FROM historial WHERE campo = 'Entrega' ORDER BY id DESC")[0]
    assert tuple(h) == ("Se conserva lo entregado; se cancela lo que faltaba (4 pieza)",
                        "Ya no se necesita el resto")


def corregir_entrega(c, n, cantidad, motivo="Se capturó mal la cantidad", folio="SOL-2026-0001"):
    url = f"/solicitud/{folio}"
    datos = {"entrega": str(n), "cantidad": cantidad, "motivo": motivo, "token": token(c, url),
             "version": str(filas("SELECT version FROM solicitudes WHERE folio = ?", folio)[0][0])}
    return c.post(url + "/entrega/corregir", data=datos, follow_redirects=True).get_data(as_text=True)


def test_ca023_corregir_entrega_con_motivo_e_historial(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6", "2026-11-01")
    html = corregir_entrega(cliente, 1, "5", "Se entregaron 5, no 6")
    assert "Entrega 1 corregida" in html
    assert falta() == 500 and estado_de("SOL-2026-0001") == "En proceso"
    h = filas("SELECT anterior, nuevo, responsable, motivo FROM historial WHERE campo = 'Entrega 1'")
    assert [tuple(x) for x in h] == [("6 pieza del 2026-11-01",
                                      "5 pieza; entregado 5 pieza, falta 5 pieza",
                                      "Laura Méndez", "Se entregaron 5, no 6")]
    assert "<b>5 pieza</b>" in cliente.get("/pendientes").get_data(as_text=True)


def test_ca023_correccion_no_supera_lo_solicitado(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6")
    assert "ERR-011" in corregir_entrega(cliente, 1, "11")
    assert "ERR-005" in corregir_entrega(cliente, 1, "5", motivo="")
    assert "ERR-001" in corregir_entrega(cliente, 1, "6")                # igual a la registrada
    assert "ERR-003" in corregir_entrega(cliente, 1, "5.5")              # pieza: solo enteros
    assert falta() == 400 and filas("SELECT COUNT(*) FROM historial WHERE campo = 'Entrega 1'")[0][0] == 0


def test_ca023_entregada_no_se_reabre_al_corregir(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6")
    entregar(cliente, "4")
    assert "ERR-003" in corregir_entrega(cliente, 2, "3")                # dejaría 1 de faltante
    assert estado_de("SOL-2026-0001") == "Entregada" and falta() == 0
    assert "SOL-2026-0001" not in cliente.get("/pendientes").get_data(as_text=True)


def test_correccion_que_completa_pasa_a_entregada(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6")
    html = corregir_entrega(cliente, 1, "10", "Se entregó todo en una sola vez")
    assert "pasó a Entregada" in html and estado_de("SOL-2026-0001") == "Entregada"
    assert "SOL-2026-0001" not in cliente.get("/pendientes").get_data(as_text=True)


def test_correccion_de_entrega_detecta_conflicto(cliente):
    registrar(cliente, cantidad="10")
    entregar(cliente, "6")
    url = "/solicitud/SOL-2026-0001"
    datos = {"entrega": "1", "cantidad": "5", "motivo": "x", "token": token(cliente, url), "version": "0"}
    assert "ERR-009" in cliente.post(url + "/entrega/corregir", data=datos).get_data(as_text=True)
    assert falta() == 400


def test_de_una_entrega_solo_se_corrige_la_cantidad(cliente):
    registrar(cliente)
    entregar(cliente, "3")
    con = seo.conectar()
    for sql in ("UPDATE entregas SET fecha_entrega = '2026-11-01'", "UPDATE entregas SET responsable = 'Otra'",
                "UPDATE entregas SET solicitud_id = 99", "DELETE FROM entregas"):
        with pytest.raises(sqlite3.DatabaseError):
            con.execute(sql)
    con.close()
