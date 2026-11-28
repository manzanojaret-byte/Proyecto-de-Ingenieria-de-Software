"""RF-005: CA-010, CA-011 y CA-014."""
import app as seo
from conftest import filas, registrar, token
from test_estados import estado, estado_de


def corregir(c, campo, valor, motivo="Corrección de captura", folio="SOL-2026-0001"):
    url = f"/solicitud/{folio}"
    datos = {"campo": campo, "valor": valor, "motivo": motivo, "token": token(c, url),
             "version": str(filas("SELECT version FROM solicitudes WHERE folio = ?", folio)[0][0])}
    return c.post(url + "/corregir", data=datos, follow_redirects=True).get_data(as_text=True)


def test_ca010_correccion_conserva_lo_anterior(cliente):
    registrar(cliente, cantidad="10")
    assert "ERR-005" in corregir(cliente, "cantidad", "8", motivo="")
    assert "ERR-003" in corregir(cliente, "cantidad", "2.5")       # P-04: antes fallaba con error 500
    assert filas("SELECT cantidad_c FROM solicitudes")[0][0] == 1000
    corregir(cliente, "cantidad", "8", motivo="Faltaron hojas para el cierre")
    h = filas("SELECT * FROM historial WHERE campo = 'Cantidad'")[0]
    assert (h["anterior"], h["nuevo"], h["motivo"], h["responsable"]) == (
        "10 pieza", "8 pieza", "Faltaron hojas para el cierre", "Laura Méndez")
    assert h["fecha_hora"] == "2026-11-02 10:00:00"
    assert filas("SELECT cantidad_c, estado FROM solicitudes")[0][:] == (800, "Registrada")


def test_ca010_otros_campos_y_validaciones(cliente):
    registrar(cliente, cantidad="3")
    corregir(cliente, "area", "contabilidad")
    corregir(cliente, "fecha_solicitud", "2026-10-29")
    assert "ERR-002" in corregir(cliente, "fecha_solicitud", "2026-12-01")
    corregir(cliente, "material", "Pegamento líquido")            # 3 piezas -> 3.00 litros
    corregir(cliente, "cantidad", "2.50")
    assert "ERR-003" in corregir(cliente, "material", "Engrapadoras")   # 2.50 no es entero
    corregir(cliente, "cantidad", "4.00")
    corregir(cliente, "material", "Engrapadoras")                 # P-02: 4.00 litros -> 4 piezas
    s = filas(seo.CONSULTA + " WHERE s.folio = 'SOL-2026-0001'")[0]
    assert (s["area"], s["fecha_solicitud"], s["material"], s["cantidad_c"]) == (
        "Contabilidad", "2026-10-29", "Engrapadoras", 400)
    assert "ERR-003" in corregir(cliente, "cantidad", "6")        # máximo de engrapadoras: 5


def test_ca011_entregada_se_corrige_sin_reabrir(cliente):
    from test_entregas import entregar
    registrar(cliente, cantidad="10")
    entregar(cliente, "10")
    assert "ERR-003" in corregir(cliente, "cantidad", "12")          # dejaría faltante: no se reabre
    corregir(cliente, "fecha_solicitud", "2026-10-29", motivo="Error de captura")
    assert estado_de("SOL-2026-0001") == "Entregada"
    assert "admite cambios de estado ni se reabre" in cliente.get("/solicitud/SOL-2026-0001").get_data(as_text=True)


def test_ca014_regla_nueva_no_cambia_lo_anterior(cliente):
    registrar(cliente, cantidad="40")                               # máximo vigente: 50
    con = seo.conectar()
    con.execute("UPDATE materiales SET maximo_c = 3000 WHERE nombre = 'Carpetas'")   # nueva regla: 30
    con.close()
    assert "ERR-003" in registrar(cliente, cantidad="40")           # la nueva aplica a las nuevas
    assert filas("SELECT cantidad_c FROM solicitudes WHERE folio = 'SOL-2026-0001'")[0][0] == 4000
    corregir(cliente, "cantidad", "45")                             # se revisa con la regla previa
    assert filas("SELECT cantidad_c FROM solicitudes WHERE folio = 'SOL-2026-0001'")[0][0] == 4500
    assert "ERR-003" in corregir(cliente, "cantidad", "51")


def test_cam001_cantidad_no_menor_que_lo_entregado(cliente):
    from test_entregas import entregar, falta
    registrar(cliente, cantidad="10")
    entregar(cliente, "6")
    assert "ERR-003" in corregir(cliente, "cantidad", "5")
    assert "ERR-003" in corregir(cliente, "material", "Lápices")     # con entregas no cambia el material
    corregir(cliente, "cantidad", "8")
    assert falta() == 200 and estado_de("SOL-2026-0001") == "En proceso"
    corregir(cliente, "cantidad", "6", motivo="Solo se necesitaban 6")
    assert estado_de("SOL-2026-0001") == "Entregada"                 # ya no falta nada (RN-018)
