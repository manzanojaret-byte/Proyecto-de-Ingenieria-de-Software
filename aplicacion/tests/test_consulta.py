"""RF-002, RF-003 y RF-006: CA-005, CA-006, CA-007, CA-013 y CA-015."""
import sqlite3

import pytest

import app as seo
from conftest import filas, registrar, token


def test_ca005_folio_existente_abre_el_detalle(cliente):
    registrar(cliente)
    r = cliente.get("/buscar?buscar=1&folio=sol-2026-0001")
    assert r.status_code == 302 and r.headers["Location"].endswith("/solicitud/SOL-2026-0001")
    html = cliente.get("/solicitud/SOL-2026-0001").get_data(as_text=True)
    assert "Historial de cambios" in html and "Alta de la solicitud" in html


def test_ca005_folio_inexistente(cliente):
    html = cliente.get("/buscar?buscar=1&folio=SOL-2026-0099").get_data(as_text=True)
    assert "ERR-006" in html


def test_ca006_dia_exacto_y_rango_con_extremos(cliente):
    for f in ("2026-10-28", "2026-10-29", "2026-10-29", "2026-10-30", "2026-10-31"):
        registrar(cliente, fecha=f)          # todas capturadas el 2026-11-02
    dia = cliente.get("/buscar?buscar=1&modo=dia&f1=2026-10-29").get_data(as_text=True)
    assert dia.count("2026-10-29</td>") == 2 and "2026-10-28</td>" not in dia
    rango = cliente.get("/buscar?buscar=1&modo=rango&f1=2026-10-28&f2=2026-10-30").get_data(as_text=True)
    assert "4 solicitud(es)" in rango and "2026-10-31</td>" not in rango
    captura = cliente.get("/buscar?buscar=1&modo=dia&f1=2026-11-02").get_data(as_text=True)
    assert "No se encontraron" in captura    # no busca por fecha de captura


def test_ca006_rango_invertido(cliente):
    html = cliente.get("/buscar?buscar=1&modo=rango&f1=2026-10-30&f2=2026-10-28").get_data(as_text=True)
    assert "ERR-007" in html


def test_ca007_filtros_combinados(cliente):
    registrar(cliente, area="1", fecha="2026-10-30")
    registrar(cliente, area="2", fecha="2026-10-30")
    registrar(cliente, area="1", fecha="2026-10-31")
    html = cliente.get("/buscar?buscar=1&modo=dia&f1=2026-10-30&area_id=1").get_data(as_text=True)
    assert "1 solicitud(es)" in html and "SOL-2026-0001" in html
    nada = cliente.get("/buscar?buscar=1&area_id=7").get_data(as_text=True)
    assert "No se encontraron solicitudes con esos criterios" in nada


def test_ca007_sin_criterios_paginado_mas_reciente_primero(cliente):
    for _ in range(12):
        registrar(cliente)
    p1 = cliente.get("/buscar?buscar=1").get_data(as_text=True)
    assert "12 solicitud(es)" in p1 and "Página 1 de 2" in p1
    assert p1.index("SOL-2026-0012") < p1.index("SOL-2026-0011")
    assert "SOL-2026-0002" not in p1
    p2 = cliente.get("/buscar?buscar=1&pagina=2").get_data(as_text=True)
    assert "SOL-2026-0002" in p2 and "SOL-2026-0001" in p2


def observar(c, texto):
    datos = {"texto": texto, "token": token(c, "/solicitud/SOL-2026-0001")}
    return c.post("/solicitud/SOL-2026-0001/observacion", data=datos,
                  follow_redirects=True).get_data(as_text=True)


def test_ca013_observaciones_con_responsable_y_limite(cliente):
    registrar(cliente, obs="Para el cierre de mes")
    observar(cliente, "Aprobó Lic. Ruiz, por correo")
    assert "ERR-003" in observar(cliente, "x" * 1001)
    assert "ERR-001" in observar(cliente, "   ")
    obs = filas("SELECT texto, responsable FROM observaciones ORDER BY id")
    assert [o["texto"] for o in obs] == ["Para el cierre de mes", "Aprobó Lic. Ruiz, por correo"]
    assert {o["responsable"] for o in obs} == {"Laura Méndez"}


def test_ca015_historial_no_se_edita_ni_borra(cliente):
    registrar(cliente, obs="Observación inicial")   # P-01: sin filas, el trigger no se dispara
    con = seo.conectar()
    for sql in ("UPDATE historial SET motivo = 'x'", "DELETE FROM historial",
                "UPDATE observaciones SET texto = 'x'"):
        with pytest.raises(sqlite3.DatabaseError):
            con.execute(sql)
    con.close()
    assert filas("SELECT COUNT(*) FROM historial")[0][0] == 1
    assert filas("SELECT texto FROM observaciones")[0][0] == "Observación inicial"
