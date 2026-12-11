from database import obtener_conexion

def obtener_parametros():
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT umbral_carga_alta, estres_medio_desde, estres_alto_desde, dias_ventana
        FROM parametro_riesgo WHERE parametro_id = 1
        """
    )
    fila = cursor.fetchone()
    cursor.close()
    conn.close()
    return {
        "umbral_carga_alta": float(fila["umbral_carga_alta"]),
        "estres_medio_desde": float(fila["estres_medio_desde"]),
        "estres_alto_desde": float(fila["estres_alto_desde"]),
        "dias_ventana": fila["dias_ventana"],
    }

def actualizar_parametros(umbral, medio, alto, dias):
    conn = obtener_conexion()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE parametro_riesgo
        SET umbral_carga_alta = %s, estres_medio_desde = %s, estres_alto_desde = %s, dias_ventana = %s
        WHERE parametro_id = 1
        """,
        (umbral, medio, alto, dias)
    )
    conn.commit()
    cursor.close()
    conn.close()