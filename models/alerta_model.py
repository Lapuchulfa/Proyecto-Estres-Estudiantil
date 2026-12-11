from database import obtener_conexion
from datetime import date


def listar_alertas():
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        Select a.alerta_id, a.estado, a.fecha, a.mensaje, a.origen, a.nivel_riesgo,
               u.nombre_usuario, u.apellido_usuario, t.nombre_tecnica
        from alerta a
        Join usuario u On u.usuario_id = a.usuario_id
        Join tecnica_manejo_estres t On t.tecnicaManejoEstres_id = a.tecnicaManejoEstres_id
        Order by a.fecha Desc, a.alerta_id Desc
        """
    )
    alertas = cursor.fetchall()
    cursor.close()
    conn.close()
    return alertas
    
def crear_alerta(mensaje, fecha, usuario_id, tecnica_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        Insert into alerta (mensaje, fecha, usuario_id, tecnicaManejoEstres_id)
        Values (%s, %s, %s, %s)
        """,
        (mensaje, fecha, usuario_id, tecnica_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    
def listar_alertas_de_usuario(usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT a.alerta_id, a.fecha, a.mensaje, a.estado, a.origen, a.nivel_riesgo,
               t.nombre_tecnica, t.descripcion, t.duracion_min
        FROM alerta a
        JOIN tecnica_manejo_estres t ON t.tecnicaManejoEstres_id = a.tecnicaManejoEstres_id
        WHERE a.usuario_id = %s AND a.estado <> 'Resuelta'
        ORDER BY a.fecha DESC, a.alerta_id DESC
        """,
        (usuario_id,)
    )
    alertas = cursor.fetchall()
    cursor.close()
    conn.close()
    return alertas

ESTADOS_ABIERTOS = ("Activa", "Aplicada")

def obtener_alerta_sistema_abierta(usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT alerta_id, nivel_riesgo FROM alerta
        WHERE usuario_id = %s AND origen = 'Sistema' AND estado IN (%s, %s)
        ORDER BY alerta_id DESC LIMIT 1
        """,
        (usuario_id, *ESTADOS_ABIERTOS)
    )
    alerta = cursor.fetchone()
    cursor.close()
    conn.close()
    return alerta

def crear_alerta_sistema(usuario_id, tecnica_id, mensaje, nivel_riesgo):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO alerta (mensaje, fecha, usuario_id, tecnicaManejoEstres_id, origen, nivel_riesgo)
        VALUES (%s, %s, %s, %s, 'Sistema', %s)
        """,
        (mensaje, date.today(), usuario_id, tecnica_id, nivel_riesgo)
    )
    conn.commit()
    cursor.close()
    conn.close()

def actualizar_nivel_alerta(alerta_id, nivel_riesgo, mensaje):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE alerta SET nivel_riesgo = %s, mensaje = %s WHERE alerta_id = %s",
        (nivel_riesgo, mensaje, alerta_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

def resolver_alertas_sistema(usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE alerta SET estado = 'Resuelta'
        WHERE usuario_id = %s AND origen = 'Sistema' AND estado IN (%s, %s)
        """,
        (usuario_id, *ESTADOS_ABIERTOS)
    )
    conn.commit()
    cursor.close()
    conn.close()
    

# Cuántas alertas hay por origen y estado (Sistema/Admin × Activa/Aplicada/Resuelta)
def resumen_alertas():
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT origen, estado, COUNT(*) AS total
        FROM alerta
        GROUP BY origen, estado
        ORDER BY origen, estado
        """
    )
    filas = cursor.fetchall()
    cursor.close()
    conn.close()
    return filas

# Alertas abiertas de cada estudiante: {usuario_id: cantidad}
def alertas_abiertas_por_usuario():
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT usuario_id, COUNT(*) FROM alerta
        WHERE estado IN (%s, %s)
        GROUP BY usuario_id
        """,
        ESTADOS_ABIERTOS
    )
    abiertas = dict(cursor.fetchall())
    cursor.close()
    conn.close()
    return abiertas

# Técnicas más recomendadas (alerta × técnica × arquetipo)
def tecnicas_mas_recomendadas(limite=5):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT t.nombre_tecnica, ar.nombre_arquetipo, COUNT(*) AS veces
        FROM alerta a
        JOIN tecnica_manejo_estres t ON t.tecnicaManejoEstres_id = a.tecnicaManejoEstres_id
        JOIN arquetipo ar ON ar.arquetipo_id = t.arquetipo_id
        GROUP BY t.tecnicaManejoEstres_id, t.nombre_tecnica, ar.nombre_arquetipo
        ORDER BY veces DESC, t.nombre_tecnica
        LIMIT %s
        """,
        (limite,)
    )
    tecnicas = cursor.fetchall()
    cursor.close()
    conn.close()
    return tecnicas