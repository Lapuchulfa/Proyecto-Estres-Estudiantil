from models.registro_estres_model import promedio_estres
from models.evento_academico_model import carga_proximos_dias
from models.usuario_model import obtener_arquetipo_de_usuario, listar_ids_estudiantes
from models.tecnica_manejo_model import tecnica_menos_recomendada
from models.parametro_model import obtener_parametros
from models.alerta_model import (obtener_alerta_sistema_abierta, crear_alerta_sistema,
                                 actualizar_nivel_alerta, resolver_alertas_sistema)

MENSAJES = {
    "Atención": "Tienes carga alta y estrés medio esta semana. Prueba esta técnica.",
    "Crítico": "Tu estrés promedio está alto. Te recomendamos aplicar esta técnica hoy.",
}


def nivel_estres(promedio, p):
    if promedio is None:
        return None
    if promedio < p["estres_medio_desde"]:
        return "Bajo"
    if promedio < p["estres_alto_desde"]:
        return "Medio"
    return "Alto"


def clasificar(promedio, carga, p):
    nivel = nivel_estres(promedio, p)
    if nivel is None:
        return "Sin datos"
    if nivel == "Alto":
        return "Crítico"
    if nivel == "Medio" and carga >= p["umbral_carga_alta"]:
        return "Atención"
    return "Normal"


# Solo calcula: no toca la BD (lo usan las métricas del admin)
def calcular_riesgo(usuario_id, p=None):
    p = p or obtener_parametros()
    estres = promedio_estres(usuario_id, p["dias_ventana"])
    carga = carga_proximos_dias(usuario_id, p["dias_ventana"])
    return {
        "estado": clasificar(estres["promedio"], carga["carga"], p),
        "promedio": estres["promedio"],
        "dias_registrados": estres["cantidad"],
        "nivel_estres": nivel_estres(estres["promedio"], p),
        "carga": carga["carga"],
        "evaluaciones": carga["cantidad"],
        "carga_alta": carga["carga"] >= p["umbral_carga_alta"],
        "dias": p["dias_ventana"],
        "umbral": p["umbral_carga_alta"],
    }


# Calcula y además crea, actualiza o resuelve la alerta automática
def evaluar_riesgo(usuario_id, p=None):
    p = p or obtener_parametros()
    riesgo = calcular_riesgo(usuario_id, p)
    estado = riesgo["estado"]

    abierta = obtener_alerta_sistema_abierta(usuario_id)
    if estado in MENSAJES:                   # Atención o Crítico
        if not abierta:
            perfil = obtener_arquetipo_de_usuario(usuario_id)
            tecnica_id = tecnica_menos_recomendada(usuario_id, perfil["arquetipo_id"])
            if tecnica_id:
                crear_alerta_sistema(usuario_id, tecnica_id, MENSAJES[estado], estado)
        elif abierta["nivel_riesgo"] != estado:
            actualizar_nivel_alerta(abierta["alerta_id"], estado, MENSAJES[estado])
    elif estado == "Normal" and abierta:
        resolver_alertas_sistema(usuario_id)

    return riesgo


# Cuando el admin cambia un dato del cálculo, se recalcula el riesgo de todos
def reevaluar_todos():
    p = obtener_parametros()                 # se leen una sola vez para todos
    ids = listar_ids_estudiantes()
    for usuario_id in ids:
        evaluar_riesgo(usuario_id, p)
    return len(ids)