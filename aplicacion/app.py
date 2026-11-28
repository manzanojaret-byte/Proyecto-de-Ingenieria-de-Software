"""Solicitudes en Orden: control de solicitudes de material de una oficina.

Aplicación web de un solo módulo (Flask + SQLite). Cada regla cita su ID del SRS
(RF, RN, ERR, PER, CAL) para mantener la trazabilidad con la especificación.
"""
import os
import re
import secrets
import shutil
import sqlite3
import sys
from contextlib import contextmanager
from datetime import date, datetime
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

ESTADOS = ["Registrada", "En proceso", "Entregada", "Cancelada"]
PENDIENTES = ("Registrada", "En proceso")  # RN-009
LIMITE_OBSERVACION = 1000                  # FUE-007
POR_PAGINA = 10                            # RN-015
RESPALDOS_A_CONSERVAR = 30                 # CAL-004 (propuesta, PEN-015)

# Catálogos aprobados por la cliente el 2026-11-03 (FUE-007).
# (nombre, unidad, presentación, decimales permitidos, máximo inclusivo)
AREAS = ["Administración", "Contabilidad", "Recursos Humanos", "Sistemas",
         "Dirección", "Archivo", "Almacén"]
MATERIALES = [
    ("Carpetas", "pieza", "1 carpeta", 0, 50),
    ("Papel bond tamaño carta", "paquete", "500 hojas", 0, 20),
    ("Folders tamaño carta", "paquete", "25 folders", 0, 10),
    ("Bolígrafos", "pieza", "1 bolígrafo", 0, 100),
    ("Lápices", "pieza", "1 lápiz", 0, 100),
    ("Marcadores", "pieza", "1 marcador", 0, 30),
    ("Grapas", "caja", "5 000 grapas 26/6", 0, 20),
    ("Engrapadoras", "pieza", "1 engrapadora", 0, 5),
    ("Cinta adhesiva", "rollo", "18 mm × 33 m", 0, 20),
    ("Pegamento líquido", "litro", "1 litro", 2, 5),
]

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
  id INTEGER PRIMARY KEY, usuario TEXT UNIQUE NOT NULL,
  nombre TEXT NOT NULL, hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS areas (
  id INTEGER PRIMARY KEY, nombre TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS materiales (
  id INTEGER PRIMARY KEY, nombre TEXT UNIQUE NOT NULL, unidad TEXT NOT NULL,
  presentacion TEXT NOT NULL, decimales INTEGER NOT NULL,
  maximo_c INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS folios (
  anio INTEGER PRIMARY KEY, ultimo INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS solicitudes (
  id INTEGER PRIMARY KEY, folio TEXT UNIQUE NOT NULL,
  fecha_solicitud TEXT NOT NULL, captura TEXT NOT NULL,
  area_id INTEGER NOT NULL REFERENCES areas(id),
  material_id INTEGER NOT NULL REFERENCES materiales(id),
  cantidad_c INTEGER NOT NULL CHECK (cantidad_c > 0),
  maximo_aplicado_c INTEGER NOT NULL,
  estado TEXT NOT NULL DEFAULT 'Registrada',
  version INTEGER NOT NULL DEFAULT 1,
  registro_usuario_id INTEGER NOT NULL REFERENCES usuarios(id));
CREATE TABLE IF NOT EXISTS observaciones (
  id INTEGER PRIMARY KEY, solicitud_id INTEGER NOT NULL REFERENCES solicitudes(id),
  texto TEXT NOT NULL, responsable TEXT NOT NULL, fecha_hora TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS historial (
  id INTEGER PRIMARY KEY, solicitud_id INTEGER NOT NULL REFERENCES solicitudes(id),
  campo TEXT NOT NULL, anterior TEXT, nuevo TEXT NOT NULL,
  responsable TEXT NOT NULL, fecha_hora TEXT NOT NULL, motivo TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_sol_fecha ON solicitudes(fecha_solicitud);
CREATE INDEX IF NOT EXISTS ix_sol_estado ON solicitudes(estado);
-- RES-004: el historial y las observaciones solo se agregan.
CREATE TRIGGER IF NOT EXISTS historial_sin_editar BEFORE UPDATE ON historial
  BEGIN SELECT RAISE(ABORT, 'El historial no se edita'); END;
CREATE TRIGGER IF NOT EXISTS historial_sin_borrar BEFORE DELETE ON historial
  BEGIN SELECT RAISE(ABORT, 'El historial no se borra'); END;
CREATE TRIGGER IF NOT EXISTS obs_sin_editar BEFORE UPDATE ON observaciones
  BEGIN SELECT RAISE(ABORT, 'Las observaciones no se editan'); END;
CREATE TRIGGER IF NOT EXISTS obs_sin_borrar BEFORE DELETE ON observaciones
  BEGIN SELECT RAISE(ABORT, 'Las observaciones no se borran'); END;
"""


def carpeta_datos():
    """Ubicación de datos y respaldos (CAL-004). Propuesta pendiente de confirmar (PEN-015)."""
    if os.environ.get("SEO_DATOS"):
        return os.environ["SEO_DATOS"]
    if os.name == "nt":
        return r"C:\SolicitudesEnOrden"
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos")


def clave_secreta(carpeta):
    """Clave de las sesiones; se crea una vez y se guarda junto a los datos."""
    ruta = os.path.join(carpeta, "clave.txt")
    if not os.path.exists(ruta):
        os.makedirs(carpeta, exist_ok=True)
        with open(ruta, "w") as f:
            f.write(secrets.token_hex(32))
    with open(ruta) as f:
        return f.read().strip()


app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SEO_CLAVE") or clave_secreta(carpeta_datos()),
    DATOS=carpeta_datos(),
    RELOJ=datetime.now,  # se reemplaza en las pruebas (reloj inyectable, R08)
)


def ruta_bd():
    return os.path.join(app.config["DATOS"], "datos", "solicitudes.db")


def ruta_respaldos():
    return os.path.join(app.config["DATOS"], "respaldos")


def ahora():
    return app.config["RELOJ"]()


def hoy():
    return ahora().date()


def marca():
    return ahora().strftime("%Y-%m-%d %H:%M:%S")


def conectar(ruta=None):
    ruta = ruta or ruta_bd()
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    con = sqlite3.connect(ruta, isolation_level=None)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def bd():
    if "bd" not in g:
        g.bd = conectar()
    return g.bd


@app.teardown_appcontext
def cerrar_bd(_):
    con = g.pop("bd", None)
    if con is not None:
        con.close()


@contextmanager
def transaccion():
    """RN-012: cada operación se confirma completa o no se confirma."""
    con = bd()
    con.execute("BEGIN IMMEDIATE")
    try:
        yield con
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise


def inicializar_bd(con):
    con.executescript(ESQUEMA)
    con.executescript(ESQUEMA_ENTREGAS)
    for nombre in AREAS:
        con.execute("INSERT OR IGNORE INTO areas(nombre) VALUES (?)", (nombre,))
    for nombre, unidad, pres, dec, maximo in MATERIALES:
        con.execute(
            "INSERT OR IGNORE INTO materiales(nombre, unidad, presentacion, decimales, maximo_c)"
            " VALUES (?,?,?,?,?)", (nombre, unidad, pres, dec, maximo * 100))


def crear_usuario(con, usuario, nombre, clave):
    con.execute("INSERT INTO usuarios(usuario, nombre, hash) VALUES (?,?,?)",
                (usuario, nombre, generate_password_hash(clave)))


# ---------- Cantidades: se guardan en centésimas para no perder precisión ----------

class ErrorRegla(Exception):
    """Error de validación con su código del SRS (ERR-xxx)."""

    def __init__(self, codigo, mensaje, campo=None):
        super().__init__(mensaje)
        self.codigo, self.mensaje, self.campo = codigo, mensaje, campo


def leer_cantidad(texto, material, maximo_c=None, campo="cantidad"):
    """RN-003: mayor que cero; entera salvo litros (hasta 2 decimales); máximo inclusivo."""
    texto = (texto or "").strip()
    if not texto:
        raise ErrorRegla("ERR-001", "Complete «Cantidad».", campo)
    if not re.fullmatch(r"\d+(\.\d+)?", texto):
        raise ErrorRegla("ERR-003", "La cantidad debe ser un número mayor que cero.", campo)
    entero, _, dec = texto.partition(".")
    if dec and material["decimales"] == 0:
        raise ErrorRegla("ERR-003", f"Este material se pide por {material['unidad']}: "
                         "solo admite números enteros.", campo)
    if len(dec) > material["decimales"]:
        raise ErrorRegla("ERR-003", "La cantidad admite hasta 2 decimales.", campo)
    return validar_centesimas(int(entero) * 100 + int((dec + "00")[:2]), material, maximo_c, campo)


def validar_centesimas(cent, material, maximo_c=None, campo="cantidad"):
    """Aplica RN-003 a una cantidad ya convertida (también al cambiar de material)."""
    if cent <= 0:
        raise ErrorRegla("ERR-003", "La cantidad debe ser un número mayor que cero.", campo)
    if material["decimales"] == 0 and cent % 100:
        raise ErrorRegla("ERR-003", f"Este material se pide por {material['unidad']}: "
                         "solo admite números enteros.", campo)
    tope = material["maximo_c"] if maximo_c is None else maximo_c
    if cent > tope:
        raise ErrorRegla("ERR-003", f"La cantidad excede el máximo permitido de "
                         f"{fmt_cantidad(tope, material)} {material['unidad']} (el máximo es inclusivo).",
                         campo)
    return cent


def fmt_cantidad(cent, material):
    return f"{cent / 100:.2f}" if material["decimales"] else str(cent // 100)


def leer_fecha(texto, etiqueta, campo):
    texto = (texto or "").strip()
    if not texto:
        raise ErrorRegla("ERR-001", f"Complete «{etiqueta}».", campo)
    try:
        return date.fromisoformat(texto)
    except ValueError:
        raise ErrorRegla("ERR-002", f"«{etiqueta}» no es una fecha válida (AAAA-MM-DD).", campo)


app.jinja_env.globals.update(fmt_cantidad=fmt_cantidad, ESTADOS=ESTADOS)


# ---------- Cuenta de la auxiliar (PER-004) y protección de formularios ----------

def usuario_actual():
    return session.get("nombre")


def requiere_sesion(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not session.get("usuario_id"):
            flash("ERR-010 Inicie sesión para continuar.", "error")
            return redirect(url_for("entrar", siguiente=request.path))
        return vista(*args, **kwargs)
    return envoltura


def nuevo_token():
    """Cada formulario lleva un token de un solo uso: evita envíos dobles (RN-012) y CSRF."""
    token = secrets.token_urlsafe(16)
    tokens = session.get("tokens", [])[-40:]
    tokens.append(token)
    session["tokens"] = tokens
    return token


def usar_token():
    token = request.form.get("token", "")
    tokens = session.get("tokens", [])
    if token not in tokens:
        return False
    tokens.remove(token)
    session["tokens"] = tokens
    return True


app.jinja_env.globals.update(nuevo_token=nuevo_token, usuario_actual=usuario_actual)


@app.route("/entrar", methods=["GET", "POST"])
def entrar():
    if request.method == "POST":
        fila = bd().execute("SELECT * FROM usuarios WHERE usuario = ?",
                            (request.form.get("usuario", "").strip(),)).fetchone()
        if fila and check_password_hash(fila["hash"], request.form.get("clave", "")):
            session.clear()
            session.update(usuario_id=fila["id"], nombre=fila["nombre"])
            al_iniciar_sesion()
            destino = request.args.get("siguiente") or ""
            return redirect(destino if destino.startswith("/") else url_for("inicio"))
        flash("Usuario o contraseña incorrectos.", "error")
    return render_template("entrar.html")


@app.route("/salir", methods=["POST"])
def salir():
    session.clear()
    flash("Sesión cerrada.", "ok")
    return redirect(url_for("entrar"))


def al_iniciar_sesion():
    """CAL-004: el primer inicio de sesión del día crea el respaldo diario."""
    if not respaldo_de_hoy():
        respaldar()



# ---------- Registrar solicitud (RF-001) ----------

def areas():
    return bd().execute("SELECT * FROM areas ORDER BY id").fetchall()


def materiales():
    return bd().execute("SELECT * FROM materiales ORDER BY id").fetchall()


def material_por_id(mid):
    return bd().execute("SELECT * FROM materiales WHERE id = ?", (mid,)).fetchone()


def anotar(con, sol_id, campo, anterior, nuevo, motivo):
    """RN-006: toda línea de historial guarda responsable (de la sesión), fecha y hora y motivo."""
    con.execute("INSERT INTO historial(solicitud_id, campo, anterior, nuevo, responsable, fecha_hora,"
                " motivo) VALUES (?,?,?,?,?,?,?)",
                (sol_id, campo, anterior, nuevo, usuario_actual(), marca(), motivo))


def validar_registro(form):
    """RN-001 a RN-004 y RN-013. Devuelve los datos limpios o lanza la primera ErrorRegla por campo."""
    errores, datos = [], {}
    try:
        f = leer_fecha(form.get("fecha_solicitud"), "Fecha de solicitud", "fecha_solicitud")
        if f > hoy():
            raise ErrorRegla("ERR-002", "La fecha de solicitud no puede ser posterior a hoy.",
                             "fecha_solicitud")
        datos["fecha_solicitud"] = f.isoformat()
    except ErrorRegla as e:
        errores.append(e)
    area = bd().execute("SELECT id FROM areas WHERE id = ?", (form.get("area_id") or 0,)).fetchone()
    if not area:
        errores.append(ErrorRegla("ERR-001", "Complete «Área».", "area_id"))
    else:
        datos["area_id"] = area["id"]
    mat = material_por_id(form.get("material_id") or 0)
    if not mat:
        errores.append(ErrorRegla("ERR-001", "Complete «Material».", "material_id"))
    else:
        datos["material_id"] = mat["id"]
        try:
            datos["cantidad_c"] = leer_cantidad(form.get("cantidad"), mat)
            datos["maximo_aplicado_c"] = mat["maximo_c"]  # RN-011: la regla vigente al registrar
        except ErrorRegla as e:
            errores.append(e)
    obs = (form.get("observacion") or "").strip()
    if len(obs) > LIMITE_OBSERVACION:
        errores.append(ErrorRegla("ERR-003", f"La observación admite hasta {LIMITE_OBSERVACION} "
                                  f"caracteres (tiene {len(obs)}).", "observacion"))
    datos["observacion"] = obs
    return datos, errores


def siguiente_folio(con):
    """RN-005: SOL-AAAA-NNNN con el año de captura; consecutivo anual que nunca se reutiliza."""
    anio = ahora().year
    fila = con.execute("SELECT ultimo FROM folios WHERE anio = ?", (anio,)).fetchone()
    numero = (fila["ultimo"] if fila else 0) + 1
    con.execute("INSERT INTO folios(anio, ultimo) VALUES (?, ?) "
                "ON CONFLICT(anio) DO UPDATE SET ultimo = excluded.ultimo", (anio, numero))
    return f"SOL-{anio}-{numero:04d}"


@app.route("/")
@requiere_sesion
def inicio():
    return redirect(url_for("pendientes"))



@app.route("/registrar", methods=["GET", "POST"])
@requiere_sesion
def registrar():
    errores, valores = [], {"fecha_solicitud": hoy().isoformat()}
    if request.method == "POST":
        valores = request.form.to_dict()
        if not usar_token():
            flash("Este formulario ya se había enviado; no se registró dos veces.", "aviso")
            return redirect(url_for("registrar"))
        datos, errores = validar_registro(request.form)
        if not errores:
            try:
                with transaccion() as con:
                    folio = siguiente_folio(con)
                    cur = con.execute(
                        "INSERT INTO solicitudes(folio, fecha_solicitud, captura, area_id, material_id,"
                        " cantidad_c, maximo_aplicado_c, registro_usuario_id)"
                        " VALUES (?,?,?,?,?,?,?,?)",
                        (folio, datos["fecha_solicitud"], marca(), datos["area_id"],
                         datos["material_id"], datos["cantidad_c"], datos["maximo_aplicado_c"],
                         session["usuario_id"]))
                    anotar(con, cur.lastrowid, "Registro", None, "Registrada", "Alta de la solicitud")
                    if datos["observacion"]:
                        con.execute("INSERT INTO observaciones(solicitud_id, texto, responsable,"
                                    " fecha_hora) VALUES (?,?,?,?)",
                                    (cur.lastrowid, datos["observacion"], usuario_actual(), marca()))
            except sqlite3.Error:
                errores = [ErrorRegla("ERR-008", "No se pudo completar la operación. No se guardó "
                                      "ningún cambio. Intente de nuevo.")]
            else:
                flash(f"Solicitud guardada: {folio} · Registrada.", "ok")
                return redirect(url_for("registrar", nuevo=folio))
    return render_template("registrar.html", areas=areas(), materiales=materiales(),
                           errores=errores, valores=valores,
                           con_error={e.campo for e in errores}, nuevo=request.args.get("nuevo"))


# ---------- Consultar detalle, historial y observaciones (RF-002, RF-006) ----------

CONSULTA = """SELECT s.*, a.nombre AS area, m.nombre AS material, m.unidad, m.presentacion,
                     m.decimales, m.maximo_c
              FROM solicitudes s JOIN areas a ON a.id = s.area_id
                                 JOIN materiales m ON m.id = s.material_id"""


def solicitud(folio):
    return bd().execute(CONSULTA + " WHERE s.folio = ?", (folio,)).fetchone()


def mostrar_detalle(folio, errores=(), valores=None, seccion=None):
    s = solicitud(folio)
    if s is None:
        abort(404)
    obs = bd().execute("SELECT * FROM observaciones WHERE solicitud_id = ? ORDER BY id",
                       (s["id"],)).fetchall()
    hist = bd().execute("SELECT * FROM historial WHERE solicitud_id = ? ORDER BY id DESC",
                        (s["id"],)).fetchall()  # SUP-010: el más reciente primero
    ents = bd().execute("SELECT * FROM entregas WHERE solicitud_id = ? ORDER BY id",
                        (s["id"],)).fetchall()
    ya = sum(e["cantidad_c"] for e in ents)
    return render_template("detalle.html", s=s, observaciones=obs, historial=hist,
                           entregas=ents, entregado=ya, falta=s["cantidad_c"] - ya,
                           hoy=hoy().isoformat(),
                           errores=errores, valores=valores or {}, seccion=seccion,
                           areas=areas(), materiales=materiales()), (400 if errores else 200)


@app.route("/solicitud/<folio>")
@requiere_sesion
def detalle(folio):
    return mostrar_detalle(folio)


@app.route("/solicitud/<folio>/observacion", methods=["POST"])
@requiere_sesion
def observar(folio):
    """RF-006: hasta 1 000 caracteres; se agregan con responsable, fecha y hora."""
    s = solicitud(folio) or abort(404)
    if not usar_token():
        return redirect(url_for("detalle", folio=folio))
    texto = (request.form.get("texto") or "").strip()
    if not texto:
        return mostrar_detalle(folio, [ErrorRegla("ERR-001", "Complete «Observación».")],
                               request.form, "observacion")
    if len(texto) > LIMITE_OBSERVACION:
        return mostrar_detalle(folio, [ErrorRegla("ERR-003", f"La observación admite hasta "
                               f"{LIMITE_OBSERVACION} caracteres (tiene {len(texto)}).")],
                               request.form, "observacion")
    with transaccion() as con:
        con.execute("INSERT INTO observaciones(solicitud_id, texto, responsable, fecha_hora)"
                    " VALUES (?,?,?,?)", (s["id"], texto, usuario_actual(), marca()))
    flash("Observación agregada; las anteriores no se modificaron.", "ok")
    return redirect(url_for("detalle", folio=folio))


# ---------- Buscar (RF-003, RN-010, RN-015) ----------

@app.route("/buscar")
@requiere_sesion
def buscar():
    a = request.args
    folio = a.get("folio", "").strip().upper()
    modo, f1, f2 = a.get("modo", "dia"), a.get("f1", "").strip(), a.get("f2", "").strip()
    area_id, estado = a.get("area_id", ""), a.get("estado", "")
    try:
        pagina = max(1, int(a.get("pagina", "1")))
    except ValueError:
        pagina = 1
    errores, resultados, total = [], None, 0
    if "buscar" in a:
        hay_filtros = bool(f1 or f2 or area_id or estado)
        if folio and not hay_filtros:  # folio exacto: abre la solicitud directamente
            if solicitud(folio):
                return redirect(url_for("detalle", folio=folio))
            errores.append(ErrorRegla("ERR-006", f"No existe una solicitud con el folio {folio}."))
        else:
            donde, params = [], []
            if folio:
                donde.append("s.folio = ?")
                params.append(folio)
            try:
                if modo == "rango" and (f1 or f2):
                    d1 = leer_fecha(f1, "Fecha inicial", "f1")
                    d2 = leer_fecha(f2, "Fecha final", "f2")
                    if d1 > d2:
                        raise ErrorRegla("ERR-007", "La fecha inicial no puede ser posterior a la final.")
                    donde.append("s.fecha_solicitud BETWEEN ? AND ?")  # extremos incluidos
                    params += [d1.isoformat(), d2.isoformat()]
                elif f1:
                    donde.append("s.fecha_solicitud = ?")
                    params.append(leer_fecha(f1, "Fecha", "f1").isoformat())
            except ErrorRegla as e:
                errores.append(e)
            if area_id:
                donde.append("s.area_id = ?")
                params.append(area_id)
            if estado in ESTADOS:
                donde.append("s.estado = ?")
                params.append(estado)
            if not errores:
                filtro = (" WHERE " + " AND ".join(donde)) if donde else ""
                # Con filtros: por fecha de solicitud y orden de captura. Sin criterios: lo más reciente.
                orden = " ORDER BY s.fecha_solicitud, s.id" if donde else " ORDER BY s.id DESC"
                total = bd().execute("SELECT COUNT(*) FROM solicitudes s" + filtro,
                                     params).fetchone()[0]
                resultados = bd().execute(CONSULTA + filtro + orden + " LIMIT ? OFFSET ?",
                                          params + [POR_PAGINA, (pagina - 1) * POR_PAGINA]).fetchall()
    paginas = max(1, -(-total // POR_PAGINA))
    return render_template("buscar.html", errores=errores, resultados=resultados, total=total,
                           pagina=pagina, paginas=paginas, areas=areas(), a=a,
                           sin_criterios=not (folio or f1 or f2 or area_id or estado))


# ---------- Cambiar estado (RF-004, RN-007) y pendientes (RF-007, RN-009) ----------

TRANSICIONES = {  # RN-007; con CAM-001 se llega a Entregada solo al completar las entregas (RN-018)
    "Registrada": ["En proceso", "Cancelada"],
    "En proceso": ["Cancelada"],
    "Entregada": [],
    "Cancelada": [],
}
app.jinja_env.globals.update(TRANSICIONES=TRANSICIONES)


class Conflicto(Exception):
    """ERR-009: la solicitud cambió desde que se mostró."""


def actualizar(con, s, campos, valores):
    """Cambia la solicitud solo si sigue en la versión mostrada (evita pisar un cambio ajeno)."""
    asignar = ", ".join(f"{c} = ?" for c in campos)
    cur = con.execute(f"UPDATE solicitudes SET {asignar}, version = version + 1 "
                      "WHERE id = ? AND version = ?", (*valores, s["id"], s["version"]))
    if cur.rowcount != 1:
        raise Conflicto()


def version_mostrada(s):
    return request.form.get("version", "") == str(s["version"])


ERR_CONFLICTO = ErrorRegla("ERR-009", "La solicitud cambió desde que la abrió; vuelva a abrirla.")


@app.route("/solicitud/<folio>/estado", methods=["POST"])
@requiere_sesion
def cambiar_estado(folio):
    s = solicitud(folio) or abort(404)
    if not usar_token():
        return redirect(url_for("detalle", folio=folio))
    destino, motivo = request.form.get("destino", ""), (request.form.get("motivo") or "").strip()
    error = None
    if not destino:
        error = ErrorRegla("ERR-001", "Elija el estado destino.")
    elif not motivo:
        error = ErrorRegla("ERR-005", "Indique el motivo del cambio.")
    elif destino not in TRANSICIONES[s["estado"]]:
        error = ErrorRegla("ERR-004", f"No se puede pasar de {s['estado']} a {destino}. "
                           "El estado y el historial quedan sin cambios.")
    elif not version_mostrada(s):
        error = ERR_CONFLICTO
    if error is None:
        try:
            with transaccion() as con:
                actualizar(con, s, ["estado"], [destino])
                anotar(con, s["id"], "Estado", s["estado"], destino, motivo)
                ya = entregado(s["id"], con)
                if destino == "Cancelada" and ya:  # CAM-001, respuesta 4: lo entregado se conserva
                    u = s["unidad"]
                    anotar(con, s["id"], "Entrega",
                           f"Entregado {fmt_cantidad(ya, s)} de {fmt_cantidad(s['cantidad_c'], s)} {u}",
                           f"Se conserva lo entregado; se cancela lo que faltaba "
                           f"({fmt_cantidad(s['cantidad_c'] - ya, s)} {u})", motivo)
        except Conflicto:
            error = ERR_CONFLICTO
    if error:
        return mostrar_detalle(folio, [error], request.form, "estado")
    flash(f"Estado actualizado a {destino} y registrado en el historial.", "ok")
    return redirect(url_for("detalle", folio=folio))


@app.route("/pendientes")
@requiere_sesion
def pendientes():
    """RN-009: Registradas y En proceso, de la fecha de solicitud más antigua a la más reciente;
    si coinciden, por orden de captura. Solo en pantalla (RES-003)."""
    filas = bd().execute(
        "SELECT q.*, q.cantidad_c - q.entregado_c AS falta_c FROM ("
        "SELECT s.*, a.nombre AS area, m.nombre AS material, m.unidad, m.decimales,"
        " (SELECT COALESCE(SUM(e.cantidad_c), 0) FROM entregas e WHERE e.solicitud_id = s.id) AS entregado_c"
        " FROM solicitudes s JOIN areas a ON a.id = s.area_id JOIN materiales m ON m.id = s.material_id"
        " WHERE s.estado IN (?, ?)) q ORDER BY q.fecha_solicitud, q.id", PENDIENTES).fetchall()
    dias = {f["id"]: (hoy() - date.fromisoformat(f["fecha_solicitud"])).days for f in filas}
    return render_template("pendientes.html", filas=filas, dias=dias)


# ---------- Corregir datos con constancia (RF-005, RN-006, RN-008, RN-011) ----------

CAMPOS_CORREGIBLES = {"fecha_solicitud": "Fecha de solicitud", "area": "Área",
                      "material": "Material", "cantidad": "Cantidad"}
app.jinja_env.globals.update(CAMPOS_CORREGIBLES=CAMPOS_CORREGIBLES)


def nuevo_valor(s, campo, texto):
    """Devuelve (columnas, valores, anterior legible, nuevo legible) o lanza ErrorRegla.
    No se corrigen folio, captura ni autoría; el estado no cambia (FUE-007)."""
    texto = (texto or "").strip()
    if campo == "fecha_solicitud":
        f = leer_fecha(texto, "Fecha de solicitud", "valor")
        if f > hoy():
            raise ErrorRegla("ERR-002", "La fecha de solicitud no puede ser posterior a hoy.")
        return ["fecha_solicitud"], [f.isoformat()], s["fecha_solicitud"], f.isoformat()
    if campo == "area":
        a = bd().execute("SELECT * FROM areas WHERE nombre = ? COLLATE NOCASE", (texto,)).fetchone()
        if not a:
            raise ErrorRegla("ERR-001", "Escriba un área del catálogo.")
        return ["area_id"], [a["id"]], s["area"], a["nombre"]
    if campo == "material":
        m = bd().execute("SELECT * FROM materiales WHERE nombre = ? COLLATE NOCASE", (texto,)).fetchone()
        if not m:
            raise ErrorRegla("ERR-001", "Escriba un material del catálogo.")
        if entregado(s["id"]):
            raise ErrorRegla("ERR-003", "No se cambia el material de una solicitud con entregas "
                             "registradas.")
        # La cantidad se revalida con la unidad y el máximo vigente del material nuevo.
        cant = validar_centesimas(s["cantidad_c"], m, campo="valor")
        return (["material_id", "cantidad_c", "maximo_aplicado_c"], [m["id"], cant, m["maximo_c"]],
                s["material"], m["nombre"])
    if campo == "cantidad":
        # RN-011: una solicitud anterior se revisa con la regla con la que se registró.
        cant = leer_cantidad(texto, s, maximo_c=s["maximo_aplicado_c"], campo="valor")
        ya = entregado(s["id"])
        if cant < ya:  # CAM-001: no por debajo de lo ya entregado
            raise ErrorRegla("ERR-003", f"La cantidad no puede ser menor que lo ya entregado "
                             f"({fmt_cantidad(ya, s)} {s['unidad']}).")
        if s["estado"] == "Entregada" and cant > ya:  # RN-008: una Entregada no se reabre
            raise ErrorRegla("ERR-003", "Una solicitud Entregada no se reabre: la cantidad no puede "
                             "quedar mayor que lo entregado.")
        return (["cantidad_c"], [cant], f"{fmt_cantidad(s['cantidad_c'], s)} {s['unidad']}",
                f"{fmt_cantidad(cant, s)} {s['unidad']}")
    raise ErrorRegla("ERR-001", "Elija el campo que desea corregir.")


@app.route("/solicitud/<folio>/corregir", methods=["POST"])
@requiere_sesion
def corregir(folio):
    s = solicitud(folio) or abort(404)
    if not usar_token():
        return redirect(url_for("detalle", folio=folio))
    campo, motivo = request.form.get("campo", ""), (request.form.get("motivo") or "").strip()
    try:
        columnas, valores, antes, despues = nuevo_valor(s, campo, request.form.get("valor"))
        if antes == despues:
            raise ErrorRegla("ERR-001", "El valor nuevo es igual al actual.")
        if not motivo:
            raise ErrorRegla("ERR-005", "Indique el motivo del cambio.")
        if not version_mostrada(s):
            raise Conflicto()
        with transaccion() as con:
            actualizar(con, s, columnas, valores)
            anotar(con, s["id"], CAMPOS_CORREGIBLES[campo], antes, despues, motivo)
            if (campo == "cantidad" and s["estado"] == "En proceso"
                    and valores[0] == entregado(s["id"], con)):  # RN-018: ya no falta nada
                con.execute("UPDATE solicitudes SET estado = 'Entregada' WHERE id = ?", (s["id"],))
                anotar(con, s["id"], "Estado", "En proceso", "Entregada",
                       "La cantidad corregida ya está entregada")
    except ErrorRegla as e:
        return mostrar_detalle(folio, [e], request.form, "correccion")
    except Conflicto:
        return mostrar_detalle(folio, [ERR_CONFLICTO], request.form, "correccion")
    flash(f"{CAMPOS_CORREGIBLES[campo]} corregida; el valor anterior quedó en el historial y el "
          f"estado sigue siendo {s['estado']}.", "ok")
    return redirect(url_for("detalle", folio=folio))


# ---------- Respaldo diario y recuperación (CAL-004, CAL-005) ----------

def respaldos():
    carpeta = ruta_respaldos()
    if not os.path.isdir(carpeta):
        return []
    return sorted((n for n in os.listdir(carpeta) if n.startswith("solicitudes_") and n.endswith(".db")),
                  reverse=True)


def archivo_nuevo(prefijo):
    base = os.path.join(ruta_respaldos(), ahora().strftime(f"{prefijo}_%Y-%m-%d_%H%M%S"))
    ruta, n = base + ".db", 1
    while os.path.exists(ruta):
        ruta, n = f"{base}_{n}.db", n + 1
    return ruta


def copiar_base(destino):
    """Copia consistente con la API de respaldo de SQLite (no copia un archivo a medio escribir)."""
    origen, copia = conectar(), sqlite3.connect(destino)
    try:
        origen.backup(copia)
    finally:
        copia.close()
        origen.close()


def respaldar():
    """Crea un respaldo y conserva solo los últimos 30."""
    os.makedirs(ruta_respaldos(), exist_ok=True)
    destino = archivo_nuevo("solicitudes")
    copiar_base(destino)
    for viejo in respaldos()[RESPALDOS_A_CONSERVAR:]:
        os.remove(os.path.join(ruta_respaldos(), viejo))
    return destino


def respaldo_de_hoy():
    return any(n.startswith(f"solicitudes_{hoy().isoformat()}") for n in respaldos())


def restaurar(archivo):
    """Restaura un respaldo. Antes guarda una copia de la base actual. El consecutivo de folios
    conserva el mayor valor entre la base actual y el respaldo, para no reutilizar un folio (RN-005)."""
    if not os.path.isfile(archivo):
        raise ValueError(f"No existe el archivo {archivo}.")
    prueba = sqlite3.connect(archivo)
    try:
        if prueba.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("El respaldo está dañado.")
        prueba.execute("SELECT COUNT(*) FROM solicitudes")
    except sqlite3.DatabaseError:
        raise ValueError("El archivo no es un respaldo de Solicitudes en Orden.") from None
    finally:
        prueba.close()
    actual = conectar()
    folios = actual.execute("SELECT anio, ultimo FROM folios").fetchall()
    actual.close()
    os.makedirs(ruta_respaldos(), exist_ok=True)
    seguridad = archivo_nuevo("antes_de_restaurar")
    copiar_base(seguridad)
    origen, destino = sqlite3.connect(archivo), conectar()
    try:
        origen.backup(destino)
        for f in folios:
            destino.execute("INSERT INTO folios(anio, ultimo) VALUES (?, ?) ON CONFLICT(anio) "
                            "DO UPDATE SET ultimo = MAX(ultimo, excluded.ultimo)", (f["anio"], f["ultimo"]))
    finally:
        origen.close()
        destino.close()
    return seguridad


@app.route("/respaldos", methods=["GET", "POST"])
@requiere_sesion
def respaldos_vista():
    if request.method == "POST" and usar_token():
        flash(f"Respaldo creado: {os.path.basename(respaldar())}.", "ok")
        return redirect(url_for("respaldos_vista"))
    lista = [(n, os.path.getsize(os.path.join(ruta_respaldos(), n))) for n in respaldos()]
    return render_template("respaldos.html", lista=lista, carpeta=ruta_respaldos(),
                           base=ruta_bd(), conservar=RESPALDOS_A_CONSERVAR)


# ---------- CAM-001: entregas parciales (RF-008, RN-016 a RN-019) ----------
# Autorizado por la cliente el 27 de noviembre de 2026 (Slack, 17:32), con las propuestas de la
# sección 7 del análisis de impacto. La copia externa del respaldo va a una memoria USB.

ESQUEMA_ENTREGAS = """
CREATE TABLE IF NOT EXISTS entregas (
  id INTEGER PRIMARY KEY, solicitud_id INTEGER NOT NULL REFERENCES solicitudes(id),
  cantidad_c INTEGER NOT NULL CHECK (cantidad_c > 0), fecha_entrega TEXT NOT NULL,
  registrada TEXT NOT NULL, responsable TEXT NOT NULL);
DROP TRIGGER IF EXISTS entregas_sin_editar;
CREATE TRIGGER entregas_sin_editar BEFORE UPDATE ON entregas
  WHEN NEW.id IS NOT OLD.id OR NEW.solicitud_id IS NOT OLD.solicitud_id
    OR NEW.fecha_entrega IS NOT OLD.fecha_entrega OR NEW.registrada IS NOT OLD.registrada
    OR NEW.responsable IS NOT OLD.responsable
  BEGIN SELECT RAISE(ABORT, 'De una entrega solo se corrige la cantidad (RN-019)'); END;
CREATE TRIGGER IF NOT EXISTS entregas_sin_borrar BEFORE DELETE ON entregas
  BEGIN SELECT RAISE(ABORT, 'Las entregas no se borran'); END;
"""


def entregado(sol_id, con=None):
    return (con or bd()).execute("SELECT COALESCE(SUM(cantidad_c), 0) FROM entregas "
                                 "WHERE solicitud_id = ?", (sol_id,)).fetchone()[0]


@app.route("/solicitud/<folio>/entrega", methods=["POST"])
@requiere_sesion
def registrar_entrega(folio):
    s = solicitud(folio) or abort(404)
    if not usar_token():
        return redirect(url_for("detalle", folio=folio))
    try:
        if s["estado"] not in PENDIENTES:
            raise ErrorRegla("ERR-004", f"No se registran entregas en una solicitud {s['estado']}.")
        ya = entregado(s["id"])
        falta = s["cantidad_c"] - ya
        cant = leer_cantidad(request.form.get("cantidad"), s, maximo_c=10 ** 12, campo="entrega")
        if cant > falta:  # RN-016
            raise ErrorRegla("ERR-011", f"La entrega ({fmt_cantidad(cant, s)}) supera lo pendiente "
                             f"({fmt_cantidad(falta, s)} {s['unidad']}). No se guardó nada.")
        f = leer_fecha(request.form.get("fecha_entrega"), "Fecha de entrega", "fecha_entrega")
        if f > hoy() or f.isoformat() < s["fecha_solicitud"]:  # RN-017
            raise ErrorRegla("ERR-012", "La fecha de entrega debe ser de hoy o anterior, y no "
                             "anterior a la fecha de solicitud.")
        if not version_mostrada(s):
            raise Conflicto()
        nuevo_falta = falta - cant
        destino = "Entregada" if nuevo_falta == 0 else "En proceso"  # RN-018
        with transaccion() as con:
            con.execute("INSERT INTO entregas(solicitud_id, cantidad_c, fecha_entrega, registrada,"
                        " responsable) VALUES (?,?,?,?,?)",
                        (s["id"], cant, f.isoformat(), marca(), usuario_actual()))
            actualizar(con, s, ["estado"], [destino])
            u = s["unidad"]
            anotar(con, s["id"], "Entrega", f"Entregado {fmt_cantidad(ya, s)} de "
                   f"{fmt_cantidad(s['cantidad_c'], s)} {u}",
                   f"Entregado {fmt_cantidad(ya + cant, s)} {u}; falta {fmt_cantidad(nuevo_falta, s)} {u}",
                   f"Entrega del {f.isoformat()}")
            if destino != s["estado"]:
                anotar(con, s["id"], "Estado", s["estado"], destino,
                       "Entrega completa" if destino == "Entregada" else "Primera entrega")
    except ErrorRegla as e:
        return mostrar_detalle(folio, [e], request.form, "entrega")
    except Conflicto:
        return mostrar_detalle(folio, [ERR_CONFLICTO], request.form, "entrega")
    if destino == "Entregada":
        flash("Entrega registrada. Se completó la cantidad: la solicitud pasó a Entregada y salió "
              "de pendientes.", "ok")
    else:
        flash(f"Entrega registrada. Faltan {fmt_cantidad(nuevo_falta, s)} {s['unidad']} bajo el "
              f"mismo folio.", "ok")
    return redirect(url_for("detalle", folio=folio))


@app.route("/solicitud/<folio>/entrega/corregir", methods=["POST"])
@requiere_sesion
def corregir_entrega(folio):
    """RN-019: corregir la cantidad de una entrega con motivo e historial. El total entregado no
    supera lo solicitado y una solicitud Entregada no vuelve a tener faltante (no se reabre)."""
    s = solicitud(folio) or abort(404)
    if not usar_token():
        return redirect(url_for("detalle", folio=folio))
    u, motivo = s["unidad"], (request.form.get("motivo") or "").strip()
    try:
        ents = bd().execute("SELECT * FROM entregas WHERE solicitud_id = ? ORDER BY id",
                            (s["id"],)).fetchall()
        n = request.form.get("entrega", "")
        if not n.isdigit() or not 1 <= int(n) <= len(ents):
            raise ErrorRegla("ERR-001", "Elija la entrega que desea corregir.")
        e = ents[int(n) - 1]
        cant = leer_cantidad(request.form.get("cantidad"), s, maximo_c=10 ** 12, campo="entrega_cant")
        if cant == e["cantidad_c"]:
            raise ErrorRegla("ERR-001", "La cantidad nueva es igual a la registrada.")
        total = sum(x["cantidad_c"] for x in ents) - e["cantidad_c"] + cant
        if total > s["cantidad_c"]:
            raise ErrorRegla("ERR-011", f"Con la corrección se habrían entregado {fmt_cantidad(total, s)}"
                             f" de {fmt_cantidad(s['cantidad_c'], s)} {u}: el total no puede superar "
                             "lo solicitado. No se guardó nada.")
        if s["estado"] == "Entregada" and total < s["cantidad_c"]:
            raise ErrorRegla("ERR-003", "Una solicitud Entregada no se reabre: la corrección dejaría "
                             f"un faltante de {fmt_cantidad(s['cantidad_c'] - total, s)} {u}. Si falta "
                             "material, registre una solicitud nueva.")
        if not motivo:
            raise ErrorRegla("ERR-005", "Indique el motivo del cambio.")
        if not version_mostrada(s):
            raise Conflicto()
        completa = s["estado"] == "En proceso" and total == s["cantidad_c"]  # RN-018
        destino = "Entregada" if completa else s["estado"]
        with transaccion() as con:
            con.execute("UPDATE entregas SET cantidad_c = ? WHERE id = ?", (cant, e["id"]))
            actualizar(con, s, ["estado"], [destino])  # también sube la versión (ERR-009)
            anotar(con, s["id"], f"Entrega {n}",
                   f"{fmt_cantidad(e['cantidad_c'], s)} {u} del {e['fecha_entrega']}",
                   f"{fmt_cantidad(cant, s)} {u}; entregado {fmt_cantidad(total, s)} {u}, "
                   f"falta {fmt_cantidad(s['cantidad_c'] - total, s)} {u}", motivo)
            if completa:
                anotar(con, s["id"], "Estado", s["estado"], destino,
                       "La entrega corregida completa la cantidad")
    except ErrorRegla as err:
        return mostrar_detalle(folio, [err], request.form, "corregir_entrega")
    except Conflicto:
        return mostrar_detalle(folio, [ERR_CONFLICTO], request.form, "corregir_entrega")
    flash(f"Entrega {n} corregida; el valor anterior quedó en el historial."
          + (" Se completó la cantidad: la solicitud pasó a Entregada." if completa else ""), "ok")
    return redirect(url_for("detalle", folio=folio))


# ---------- Línea de comandos ----------

USO = """Uso:
  python app.py inicializar         Crea la base de datos, los catálogos y la cuenta de la auxiliar
  python app.py respaldar           Crea un respaldo ahora
  python app.py restaurar ARCHIVO   Restaura un respaldo (antes guarda una copia de la base actual)
  python app.py                     Inicia el sistema en http://127.0.0.1:5000"""


def main(argv):
    if argv[:1] == ["inicializar"]:
        import getpass
        con = conectar()
        inicializar_bd(con)
        if con.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]:
            print("La base ya tiene la cuenta de la auxiliar.")
        else:
            usuario = input("Usuario de la auxiliar: ").strip()
            nombre = input("Nombre completo: ").strip()
            clave = getpass.getpass("Contraseña: ")
            crear_usuario(con, usuario, nombre, clave)
            print("Cuenta creada.")
        print("Datos en:", ruta_bd())
    elif argv[:1] == ["respaldar"]:
        print("Respaldo creado:", respaldar())
    elif argv[:1] == ["restaurar"] and len(argv) == 2:
        try:
            seguridad = restaurar(argv[1])
        except (ValueError, sqlite3.DatabaseError) as e:
            print("No se restauró nada:", e)
            return 1
        print("Copia de la base anterior:", seguridad)
        print("Respaldo restaurado:", argv[1])
    elif not argv:

        import webbrowser
        inicializar_bd(conectar())
        webbrowser.open("http://127.0.0.1:5000")
        app.run(host="127.0.0.1", port=5000)
    else:
        print(USO)


if __name__ == "__main__":
    main(sys.argv[1:])
