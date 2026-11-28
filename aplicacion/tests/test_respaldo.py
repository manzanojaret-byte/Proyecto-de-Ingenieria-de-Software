"""CAL-004: CA-017 respaldo y recuperación; respaldo diario y consecutivo de folios."""
import os
import shutil

import pytest

import app as seo
from conftest import filas, registrar, token
from test_estados import estado


def entrar(c):
    c.post("/salir")
    c.post("/entrar", data={"usuario": "lmendez", "clave": "clave-segura"})


def test_respaldo_diario_una_vez_por_dia(cliente, reloj):
    assert len(seo.respaldos()) == 1          # lo creó el primer inicio de sesión
    entrar(cliente)
    assert len(seo.respaldos()) == 1          # mismo día: no repite
    reloj.poner("2026-11-03 08:30:00")
    entrar(cliente)
    assert len(seo.respaldos()) == 2


def test_conserva_los_ultimos_30(cliente, reloj):
    for i in range(35):
        reloj.poner(f"2026-11-02 11:{i:02d}:00")
        seo.respaldar()
    assert len(seo.respaldos()) == 30


def test_ca017_restaurar_respaldo_desde_la_usb(cliente, tmp_path):
    from test_entregas import entregar, falta
    registrar(cliente, cantidad="10")
    registrar(cliente, cantidad="5")
    estado(cliente, "SOL-2026-0002", "En proceso", "Material disponible")
    entregar(cliente, "6")                    # CAM-001: una solicitud con entrega parcial
    cliente.post("/respaldos", data={"token": token(cliente, "/respaldos")})
    usb = tmp_path / "USB"                    # al cierre, la auxiliar copia el respaldo a la USB
    usb.mkdir()
    archivo = str(usb / seo.respaldos()[0])
    shutil.copy(os.path.join(seo.ruta_respaldos(), seo.respaldos()[0]), archivo)
    registrar(cliente, cantidad="7")          # se registra después del respaldo
    seguridad = seo.restaurar(archivo)
    assert os.path.exists(seguridad) and "antes_de_restaurar_" in seguridad
    s = filas("SELECT folio, estado, cantidad_c FROM solicitudes ORDER BY id")
    assert [tuple(x) for x in s] == [("SOL-2026-0001", "En proceso", 1000),
                                     ("SOL-2026-0002", "En proceso", 500)]   # pérdida esperada: 0003
    assert falta() == 400                     # se conservan folio, lo entregado y lo pendiente
    assert filas("SELECT cantidad_c, fecha_entrega FROM entregas")[0][:] == (600, "2026-11-02")


def test_restaurar_no_reutiliza_folios(cliente):
    registrar(cliente)
    archivo = seo.respaldar()
    registrar(cliente)                        # SOL-2026-0002 se pierde al restaurar
    seo.restaurar(archivo)
    registrar(cliente)
    assert filas("SELECT MAX(folio) FROM solicitudes")[0][0] == "SOL-2026-0003"


def test_restaurar_un_archivo_que_no_es_respaldo(cliente, tmp_path):
    registrar(cliente)
    falso = tmp_path / "notas.db"
    falso.write_text("no es una base de datos")
    for archivo in (str(falso), str(tmp_path / "no_existe.db")):
        with pytest.raises((ValueError, seo.sqlite3.DatabaseError)):
            seo.restaurar(archivo)
    assert not os.path.exists(tmp_path / "no_existe.db")      # no deja un archivo vacío en la USB
    assert filas("SELECT COUNT(*) FROM solicitudes")[0][0] == 1
