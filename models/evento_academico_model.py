from database import obtener_conexion

# Admin: supervisión de todos los eventos
def listar_eventos():
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        Select e.eventoAcademico_id, e.materia, e.tipo, e.fecha, e.peso, e.estado, u.nombre_usuario, u.apellido_usuario
        from evento_academico e
        join usuario u On u.usuario_id = e.usuario_id
        Order by e.fecha
        """
    )
    eventos = cursor.fetchall()
    cursor.close()
    conn.close()
    return eventos

def crear_evento(materia, tipo, fecha, peso, estado, usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        Insert into evento_academico (materia, tipo, fecha, peso, estado, usuario_id)
        Values (%s, %s, %s, %s, %s, %s)
        """,
        (materia, tipo, fecha, peso, estado, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

# Core: evaluaciones del estudiante dentro de su semestre
def listar_evaluaciones(usuario_id, inicio, fin):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT eventoAcademico_id, materia, tipo, fecha, peso, estado
        FROM evento_academico
        WHERE usuario_id = %s AND fecha BETWEEN %s AND %s
        ORDER BY fecha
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
        SELECT eventoAcademico_id, materia, tipo, fecha, peso, estado
        FROM evento_academico
        WHERE eventoAcademico_id = %s AND usuario_id = %s
        """,
        (evento_id, usuario_id)
    )
    evaluacion = cursor.fetchone()
    cursor.close()
    conn.close()
    return evaluacion

def actualizar_evaluacion(evento_id, usuario_id, materia, tipo, fecha, peso, estado):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE evento_academico
        SET materia = %s, tipo = %s, fecha = %s, peso = %s, estado = %s
        WHERE eventoAcademico_id = %s AND usuario_id = %s
        """,
        (materia, tipo, fecha, peso, estado, evento_id, usuario_id)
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