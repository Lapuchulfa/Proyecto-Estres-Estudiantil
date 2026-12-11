from collections import Counter
from models.usuario_model import listar_estudiantes_con_arquetipo
from models.alerta_model import alertas_abiertas_por_usuario, resumen_alertas, tecnicas_mas_recomendadas
from models.parametro_model import obtener_parametros
from utils.riesgo import calcular_riesgo

ESTADOS = ("Crítico", "Atención", "Normal", "Sin datos")


def promedio(valores):
    valores = [v for v in valores if v is not None]
    return round(sum(valores) / len(valores), 1) if valores else None


def armar_metricas():
    p = obtener_parametros()
    abiertas = alertas_abiertas_por_usuario()

    # 1. Riesgo de cada estudiante (sin modificar la BD)
    estudiantes = []
    for e in listar_estudiantes_con_arquetipo():
        riesgo = calcular_riesgo(e["usuario_id"], p)
        estudiantes.append({**e, **riesgo, "alertas_abiertas": abiertas.get(e["usuario_id"], 0)})
    estudiantes.sort(key=lambda e: ESTADOS.index(e["estado"]))   # los más graves primero

    # 2. Cuántos hay en cada estado
    conteo = Counter(e["estado"] for e in estudiantes)
    por_estado = {estado: conteo.get(estado, 0) for estado in ESTADOS}

    # 3. Promedios por arquetipo
    grupos = {}
    for e in estudiantes:
        grupos.setdefault(e["nombre_arquetipo"], []).append(e)
    por_arquetipo = [
        {
            "arquetipo": nombre,
            "estudiantes": len(lista),
            "estres": promedio(e["promedio"] for e in lista),
            "carga": promedio(e["carga"] for e in lista),
            "en_riesgo": sum(1 for e in lista if e["estado"] in ("Crítico", "Atención")),
        }
        for nombre, lista in sorted(grupos.items())
    ]

    return {
        "parametros": p,
        "total": len(estudiantes),
        "por_estado": por_estado,
        "estudiantes": estudiantes,
        "por_arquetipo": por_arquetipo,
        "alertas": resumen_alertas(),
        "tecnicas": tecnicas_mas_recomendadas(),
    }