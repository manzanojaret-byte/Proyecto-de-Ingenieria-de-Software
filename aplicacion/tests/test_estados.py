"""RF-004 y RF-007 con CAM-001: CA-003, CA-008, CA-009, CA-012 y ERR-009.
Con entregas parciales, Entregada se alcanza al completar la cantidad (RN-018)."""
from conftest import filas, registrar, token


def entregar_todo(c, folio):
    from test_entregas import entregar
    s = filas("SELECT cantidad_c FROM solicitudes WHERE folio = ?", folio)[0][0]
    return entregar(c, str(s // 100), folio=folio)


def estado(c, folio, destino, motivo="Motivo de prueba", version=None):
    url = f"/solicitud/{folio}"
    datos = {"destino": destino, "motivo": motivo, "token": token(c, url)}
    datos["version"] = version if version is not None else str(
        filas("SELECT version FROM solicitudes WHERE folio = ?", folio)[0][0])
    return c.post(url + "/estado", data=datos, follow_redirects=True).get_data(as_text=True)


def estado_de(folio):
    return filas("SELECT estado FROM solicitudes WHERE folio = ?", folio)[0][0]


def test_ca008_recorrido_completo_con_historial(cliente):
    registrar(cliente)
    registrar(cliente)
    estado(cliente, "SOL-2026-0001", "En proceso", "Material disponible")
    entregar_todo(cliente, "SOL-2026-0001")
    estado(cliente, "SOL-2026-0002", "En proceso")
    estado(cliente, "SOL-2026-0002", "Cancelada", "Duplicada")
    assert estado_de("SOL-2026-0001") == "Entregada" and estado_de("SOL-2026-0002") == "Cancelada"
    h = filas("SELECT anterior, nuevo, motivo, responsable FROM historial h JOIN solicitudes s "
              "ON s.id = h.solicitud_id WHERE s.folio = 'SOL-2026-0001' AND campo = 'Estado' ORDER BY h.id")
    assert [(x["anterior"], x["nuevo"], x["motivo"]) for x in h] == [
        ("Registrada", "En proceso", "Material disponible"),
        ("En proceso", "Entregada", "Entrega completa")]
    assert h[0]["responsable"] == "Laura Méndez"


def test_ca009_transiciones_no_permitidas(cliente):
    registrar(cliente)
    registrar(cliente)
    assert "ERR-004" in estado(cliente, "SOL-2026-0001", "Entregada")        # salto
    estado(cliente, "SOL-2026-0002", "En proceso")
    assert "ERR-004" in estado(cliente, "SOL-2026-0002", "Entregada")        # ya no se marca a mano
    entregar_todo(cliente, "SOL-2026-0002")
    assert "ERR-004" in estado(cliente, "SOL-2026-0002", "En proceso")       # reabrir
    assert "ERR-005" in estado(cliente, "SOL-2026-0001", "Cancelada", motivo="  ")
    assert estado_de("SOL-2026-0001") == "Registrada" and estado_de("SOL-2026-0002") == "Entregada"
    assert filas("SELECT COUNT(*) FROM historial WHERE campo = 'Estado'")[0][0] == 2   # proceso y entrega


def test_ca003_folio_de_cancelada_no_se_reutiliza(cliente):
    registrar(cliente)
    registrar(cliente)
    estado(cliente, "SOL-2026-0002", "Cancelada", "Duplicada")
    registrar(cliente)
    assert filas("SELECT MAX(folio) FROM solicitudes")[0][0] == "SOL-2026-0003"


def test_err009_version_vieja_no_pisa_cambios(cliente):
    registrar(cliente)
    assert "ERR-009" in estado(cliente, "SOL-2026-0001", "En proceso", version="0")
    assert estado_de("SOL-2026-0001") == "Registrada"


def test_ca012_pendientes_en_orden_sin_finales(cliente):
    registrar(cliente, fecha="2026-10-30")   # 0001
    registrar(cliente, fecha="2026-10-28")   # 0002
    registrar(cliente, fecha="2026-10-30")   # 0003: empata con 0001, va después por captura
    registrar(cliente, fecha="2026-10-27")   # 0004 -> Entregada
    registrar(cliente, fecha="2026-10-26")   # 0005 -> Cancelada
    estado(cliente, "SOL-2026-0001", "En proceso")
    estado(cliente, "SOL-2026-0004", "En proceso")
    entregar_todo(cliente, "SOL-2026-0004")
    estado(cliente, "SOL-2026-0005", "Cancelada")
    html = cliente.get("/pendientes").get_data(as_text=True)
    orden = [f for f in ("SOL-2026-0002", "SOL-2026-0001", "SOL-2026-0003") if f in html]
    assert sorted(orden, key=html.index) == ["SOL-2026-0002", "SOL-2026-0001", "SOL-2026-0003"]
    assert "SOL-2026-0004" not in html and "SOL-2026-0005" not in html


def test_ca007_estado_combinado_con_area(cliente):
    registrar(cliente, area="1")
    registrar(cliente, area="1")
    estado(cliente, "SOL-2026-0002", "En proceso")
    html = cliente.get("/buscar?buscar=1&area_id=1&estado=En+proceso").get_data(as_text=True)
    assert "1 solicitud(es)" in html and "SOL-2026-0002" in html
