from datetime import date, timedelta
from database import obtener_conexion

def obtener_registro_de_hoy(usuario_id):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        Select registroEstres_id, nivel, causa from registro_estres
        where usuario_id = %s and fecha = %s
        """,
        (usuario_id, date.today())
        )
    registro = cursor.fetchone()
    cursor.close()
    conn.close()
    return registro

def crear_registro( usuario_id, nivel, causa):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        "Insert into registro_estres (nivel, causa, fecha, usuario_id) values (%s, %s, %s, %s)",
        (nivel, causa, date.today(), usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    
def actualizar_registro(registro_id, usuario_id, nivel, causa):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE registro_estres SET nivel = %s, causa = %s
        WHERE registroEstres_id = %s AND usuario_id = %s
        """,
        (nivel, causa, registro_id, usuario_id)
    )
    conn.commit()
    cursor.close()
    conn.close()

def listar_registros_recientes(usuario_id, dias=7):
    desde = date.today() - timedelta(days=dias - 1)
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT fecha, nivel, causa FROM registro_estres
        WHERE usuario_id = %s AND fecha >= %s
        ORDER BY fecha DESC
        """,
        (usuario_id, desde)
    )
    registros = cursor.fetchall()
    cursor.close()
    conn.close()
    return registros
    

# Estrés promedio = Σ nivel / n de los últimos 7 días (fórmula del core)
def promedio_estres(usuario_id, dias=7):
    desde = date.today() - timedelta(days=dias - 1)
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT AVG(nivel) AS promedio, COUNT(*) AS cantidad FROM registro_estres
        WHERE usuario_id = %s AND fecha >= %s
        """,
        (usuario_id, desde)
    )
    fila = cursor.fetchone()
    cursor.close()
    conn.close()
    promedio = round(float(fila["promedio"]), 1) if fila["promedio"] is not None else None
    return {"promedio": promedio, "cantidad": fila["cantidad"]}