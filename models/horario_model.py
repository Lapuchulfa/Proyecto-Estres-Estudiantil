from database import obtener_conexion

# CAST(... AS CHAR) da "07:00:00"; LEFT(..., 5) deja "07:00"
Campos = """
            horario_id, materia, dia_semana,
            LEFT(CAST(hora_inicio AS CHAR), 5) AS hora_inicio,
            LEFT(CAST(hora_fin AS CHAR), 5) AS hora_fin
         """

def listar_horario(usuario_id, semestre_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        f"Select {Campos} from horario_clase where usuario_id = %s and semestre_id = %s "
        "Order by dia_semana, hora_inicio",
        (usuario_id, semestre_id)
    )
    clases = cursor.fetchall()
    cursor.close()
    conn.close()
    return clases

def obtener_clase(horario_id, usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        f"Select {Campos} from horario_clase where horario_id = %s And usuario_id = %s",
        (horario_id, usuario_id)
    )
    clase = cursor.fetchone()
    cursor.close()
    conn.close()
    return clase

def existe_cruce(usuario_id, semestre_id, dia, inicio, fin, excluir_id=None):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 1 FROM horario_clase
        WHERE usuario_id = %s AND semestre_id = %s AND dia_semana = %s
          AND hora_inicio < %s AND hora_fin > %s
          AND horario_id <> %s
        """,
        (usuario_id, semestre_id, dia, fin, inicio, excluir_id or 0)
    )
    cruce = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    return cruce

def crear_clase(usuario_id, semestre_id, materia, dia, inicio, fin):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO horario_clase (materia, dia_semana, hora_inicio, hora_fin, usuario_id, semestre_id)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (materia, dia, inicio, fin, usuario_id, semestre_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

def actualizar_clase(horario_id, usuario_id, materia, dia, inicio, fin):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE horario_clase
        SET materia = %s, dia_semana = %s, hora_inicio = %s, hora_fin = %s
        WHERE horario_id = %s AND usuario_id = %s
        """,
        (materia, dia, inicio, fin, horario_id, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

def eliminar_clase(horario_id, usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM horario_clase WHERE horario_id = %s AND usuario_id = %s",
        (horario_id, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    
# Materias distintas del horario del semestre: alimentan el dropdown de evaluaciones
def materias_del_horario(usuario_id, semestre_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT DISTINCT materia FROM horario_clase
        WHERE usuario_id = %s AND semestre_id = %s
        ORDER BY materia
        """,
        (usuario_id, semestre_id)
    )
    materias = [fila[0] for fila in cursor.fetchall()]
    cursor.close()
    conn.close()
    return materias