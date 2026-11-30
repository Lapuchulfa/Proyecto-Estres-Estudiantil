from database import obtener_conexion

# El semestre actual es el que todavía no termina
def obtener_semestre_actual(usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT semestre_id, nombre, fecha_inicio, fecha_fin FROM semestre
        WHERE usuario_id = %s AND fecha_fin >= CURDATE()
        ORDER BY fecha_inicio LIMIT 1
        """,
        (usuario_id,)
    )
    semestre = cursor.fetchone()
    cursor.close()
    conn.close()
    return semestre

# Dos rangos se cruzan si uno empieza antes de que termine el otro y termina después de que empiece el otro
def existe_cruce_semestre(usuario_id, inicio, fin):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 1 FROM semestre
        WHERE usuario_id = %s AND fecha_inicio <= %s AND fecha_fin >= %s
        """,
        (usuario_id, fin, inicio)
    )
    cruce = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    return cruce

def crear_semestre(usuario_id, nombre, inicio, fin):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO semestre (nombre, fecha_inicio, fecha_fin, usuario_id) VALUES (%s, %s, %s, %s)",
        (nombre, inicio, fin, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()