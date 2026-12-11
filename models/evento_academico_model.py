from datetime import date, timedelta
from database import obtener_conexion

# Admin: supervisión de todos los eventos (3 tablas: evento × usuario × tipo)
def listar_eventos():
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT e.eventoAcademico_id, e.materia, t.nombre AS tipo, t.peso, e.fecha, e.estado,
               u.nombre_usuario, u.apellido_usuario
        FROM evento_academico e
        JOIN usuario u ON u.usuario_id = e.usuario_id
        JOIN tipo_evaluacion t ON t.tipo_id = e.tipo_id
        ORDER BY e.fecha
        """
    )
    eventos = cursor.fetchall()
    cursor.close()
    conn.close()
    return eventos

def crear_evento(materia, tipo_id, fecha, estado, usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO evento_academico (materia, tipo_id, fecha, estado, usuario_id)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (materia, tipo_id, fecha, estado, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

# Core: evaluaciones del estudiante en un rango de fechas
def listar_evaluaciones(usuario_id, inicio, fin):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT e.eventoAcademico_id, e.materia, t.nombre AS tipo, t.peso, e.fecha, e.estado
        FROM evento_academico e
        JOIN tipo_evaluacion t ON t.tipo_id = e.tipo_id
        WHERE e.usuario_id = %s AND e.fecha BETWEEN %s AND %s
        ORDER BY e.fecha
        """,
        (usuario_id, inicio, fin)
    )
    evaluaciones = cursor.fetchall()
    cursor.close()
    conn.close()
    return evaluaciones

def obtener_evaluacion(evento_id, usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT eventoAcademico_id, materia, tipo_id, fecha, estado
        FROM evento_academico
        WHERE eventoAcademico_id = %s AND usuario_id = %s
        """,
        (evento_id, usuario_id)
    )
    evaluacion = cursor.fetchone()
    cursor.close()
    conn.close()
    return evaluacion

def actualizar_evaluacion(evento_id, usuario_id, materia, tipo_id, fecha, estado):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE evento_academico
        SET materia = %s, tipo_id = %s, fecha = %s, estado = %s
        WHERE eventoAcademico_id = %s AND usuario_id = %s
        """,
        (materia, tipo_id, fecha, estado, evento_id, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

def eliminar_evaluacion(evento_id, usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM evento_academico WHERE eventoAcademico_id = %s AND usuario_id = %s",
        (evento_id, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

# Carga = Σ peso de los próximos 7 días; el peso viene del admin (JOIN con tipo_evaluacion)
def carga_proximos_dias(usuario_id, dias=7):
    hoy = date.today()
    hasta = hoy + timedelta(days=dias - 1)
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT COALESCE(SUM(t.peso), 0) AS carga, COUNT(*) AS cantidad
        FROM evento_academico e
        JOIN tipo_evaluacion t ON t.tipo_id = e.tipo_id
        WHERE e.usuario_id = %s AND e.fecha BETWEEN %s AND %s AND e.estado <> 'Completado'
        """,
        (usuario_id, hoy, hasta)
    )
    fila = cursor.fetchone()
    cursor.close()
    conn.close()
    return {"carga": float(fila["carga"]), "cantidad": fila["cantidad"]}