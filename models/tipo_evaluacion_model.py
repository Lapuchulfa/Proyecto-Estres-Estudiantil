from database import obtener_conexion

# Lista los tipos y cuántas evaluaciones usa cada uno (LEFT JOIN: incluye los que tienen 0)
def listar_tipos():
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT t.tipo_id, t.nombre, t.peso, COUNT(e.eventoAcademico_id) AS evaluaciones
        FROM tipo_evaluacion t
        LEFT JOIN evento_academico e ON e.tipo_id = t.tipo_id
        GROUP BY t.tipo_id, t.nombre, t.peso
        ORDER BY t.peso, t.nombre
        """
    )
    tipos = cursor.fetchall()
    cursor.close()
    conn.close()
    return tipos

def obtener_tipo(tipo_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT tipo_id, nombre, peso FROM tipo_evaluacion WHERE tipo_id = %s", (tipo_id,))
    tipo = cursor.fetchone()
    cursor.close()
    conn.close()
    return tipo

def existe_nombre_tipo(nombre, excluir_id=None):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM tipo_evaluacion WHERE LOWER(nombre) = LOWER(%s) AND tipo_id <> %s",
        (nombre, excluir_id or 0)
    )
    existe = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    return existe

def crear_tipo(nombre, peso):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tipo_evaluacion (nombre, peso) VALUES (%s, %s)", (nombre, peso))
    conn.commit()
    cursor.close()
    conn.close()

def actualizar_tipo(tipo_id, nombre, peso):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tipo_evaluacion SET nombre = %s, peso = %s WHERE tipo_id = %s",
        (nombre, peso, tipo_id)
    )
    conn.commit()
    cursor.close()
    conn.close()