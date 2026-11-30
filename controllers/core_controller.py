from flask import Blueprint, render_template, session, request, redirect, url_for, flash
from utils.auth import exigir_rol
from models.alerta_model import listar_alertas_de_usuario
from utils.cuestionario import Preguntas, calcular_arquetipo
from models.usuario_model import obtener_arquetipo_de_usuario, actualizar_arquetipo
from models.semestre_model import obtener_semestre_actual, existe_cruce_semestre, crear_semestre
from utils.validaciones import (validar_clase, validar_semestre, validar_evento,
                                DIAS_SEMANA, TIPOS_EVENTOS, ESTADOS_EVENTO)
from models.horario_model import (
    listar_horario, obtener_clase, existe_cruce, crear_clase, actualizar_clase, eliminar_clase,
    materias_del_horario
)
from models.evento_academico_model import (
    listar_evaluaciones, obtener_evaluacion, crear_evento, actualizar_evaluacion, eliminar_evaluacion
)

core_bp = Blueprint("core", __name__, url_prefix="/core")

@core_bp.before_request
def proteger_core():
    respuesta = exigir_rol("Estudiante")
    if respuesta:
        return respuesta

    if request.endpoint == "core.cuestionario":
        return

    # 1. Sin arquetipo no hay recomendaciones: primero el cuestionario
    perfil = obtener_arquetipo_de_usuario(session["usuario_id"])
    if not perfil or perfil["arquetipo_id"] is None:
        flash("Antes de empezar, responde este breve cuestionario.", "success")
        return redirect(url_for("core.cuestionario"))

    # 2. Sin semestre no hay horario: luego registrar el semestre
    if request.endpoint != "core.semestre_nuevo" and not obtener_semestre_actual(session["usuario_id"]):
        flash("Registra las fechas de tu semestre actual.", "success")
        return redirect(url_for("core.semestre_nuevo"))

@core_bp.route("/dashboard")
def dashboard():
    return render_template(
        "core/dashboard.html",
        nombre=session["nombre"],
        perfil=obtener_arquetipo_de_usuario(session["usuario_id"]),
        alertas=listar_alertas_de_usuario(session["usuario_id"]),
    )

@core_bp.route("/cuestionario", methods=["GET", "POST"])
def cuestionario():
    if request.method == "GET":
        return render_template("core/cuestionario.html", preguntas=Preguntas, datos={}, errores=[])

    arquetipo_id, errores = calcular_arquetipo(request.form)
    if errores:
        return render_template("core/cuestionario.html", preguntas=Preguntas,
                               datos=request.form, errores=errores), 400

    actualizar_arquetipo(session["usuario_id"], arquetipo_id)
    perfil = obtener_arquetipo_de_usuario(session["usuario_id"])
    flash(f"Tu arquetipo de afrontamiento es: {perfil['nombre_arquetipo']}.", "success")
    return redirect(url_for("core.dashboard"))

# Semestre
@core_bp.route("/semestre/nuevo", methods=["GET", "POST"])
def semestre_nuevo():
    if request.method == "GET":
        return render_template("core/semestre_form.html", datos={}, errores=[])

    semestre, errores = validar_semestre(
        request.form.get("nombre"), request.form.get("fecha_inicio"), request.form.get("fecha_fin")
    )
    if not errores and existe_cruce_semestre(session["usuario_id"],
                                             semestre["fecha_inicio"], semestre["fecha_fin"]):
        errores.append("Esas fechas se cruzan con otro semestre que ya registraste.")
    if errores:
        return render_template("core/semestre_form.html", datos=request.form, errores=errores), 400

    crear_semestre(session["usuario_id"], semestre["nombre"],
                   semestre["fecha_inicio"], semestre["fecha_fin"])
    flash("Semestre registrado. Ahora agrega tus clases.", "success")
    return redirect(url_for("core.horario"))

# Horario de clases
def semestre_id_actual():
    # El before_request ya garantizó que existe un semestre actual
    return obtener_semestre_actual(session["usuario_id"])["semestre_id"]

def mostrar_formulario_clase(datos, errores, titulo, status=200):
    return render_template("core/clase_form.html", dias=DIAS_SEMANA,
                           datos=datos, errores=errores, titulo=titulo), status

def validar_formulario_clase(excluir_id=None):
    clase, errores = validar_clase(
        request.form.get("materia"), request.form.get("dia_semana"),
        request.form.get("hora_inicio"), request.form.get("hora_fin"),
    )
    if not errores and existe_cruce(session["usuario_id"], semestre_id_actual(), clase["dia"],
                                    clase["hora_inicio"], clase["hora_fin"], excluir_id):
        errores.append("Esa clase se cruza con otra que ya tienes ese día.")
    return clase, errores

@core_bp.route("/horario")
def horario():
    return render_template("core/horario.html",
                           clases=listar_horario(session["usuario_id"], semestre_id_actual()),
                           dias=DIAS_SEMANA)

@core_bp.route("/horario/nueva", methods=["GET", "POST"])
def clase_nueva():
    if request.method == "GET":
        return mostrar_formulario_clase({}, [], "Nueva clase")

    clase, errores = validar_formulario_clase()
    if errores:
        return mostrar_formulario_clase(request.form, errores, "Nueva clase", 400)

    crear_clase(session["usuario_id"], semestre_id_actual(), clase["materia"], clase["dia"],
                clase["hora_inicio"], clase["hora_fin"])
    flash("Clase agregada a tu horario.", "success")
    return redirect(url_for("core.horario"))

@core_bp.route("/horario/<int:horario_id>/editar", methods=["GET", "POST"])
def clase_editar(horario_id):
    existente = obtener_clase(horario_id, session["usuario_id"])
    if not existente:
        flash("Esa clase no existe en tu horario.", "mistake")
        return redirect(url_for("core.horario"))

    if request.method == "GET":
        datos = dict(existente, dia_semana=str(existente["dia_semana"]))
        return mostrar_formulario_clase(datos, [], "Editar clase")

    clase, errores = validar_formulario_clase(excluir_id=horario_id)
    if errores:
        return mostrar_formulario_clase(request.form, errores, "Editar clase", 400)

    actualizar_clase(horario_id, session["usuario_id"], clase["materia"], clase["dia"],
                     clase["hora_inicio"], clase["hora_fin"])
    flash("Clase actualizada.", "success")
    return redirect(url_for("core.horario"))

@core_bp.route("/horario/<int:horario_id>/eliminar", methods=["POST"])
def clase_eliminar(horario_id):
    if not obtener_clase(horario_id, session["usuario_id"]):
        flash("Esa clase no existe en tu horario.", "mistake")
    else:
        eliminar_clase(horario_id, session["usuario_id"])
        flash("Clase eliminada del horario.", "success")
    return redirect(url_for("core.horario"))

# Evaluaciones (deberes, quizzes, proyectos, exámenes)
def mostrar_formulario_evaluacion(datos, errores, titulo, editar=False, status=200):
    return render_template(
        "core/evaluacion_form.html",
        materias=materias_del_horario(session["usuario_id"], semestre_id_actual()),
        tipos=TIPOS_EVENTOS, estados=ESTADOS_EVENTO,
        datos=datos, errores=errores, titulo=titulo, editar=editar,
    ), status

def validar_formulario_evaluacion(estado):
    evento, errores = validar_evento(
        request.form.get("materia"), request.form.get("tipo"),
        request.form.get("peso"), request.form.get("fecha"), estado,
    )
    semestre = obtener_semestre_actual(session["usuario_id"])

    # Dato del dropdown: el back comprueba que la materia sea de SU horario
    materias = materias_del_horario(session["usuario_id"], semestre["semestre_id"])
    if evento["materia"] and evento["materia"] not in materias:
        errores.append("La materia no está en tu horario de este semestre.")

    if evento["fecha"] and not semestre["fecha_inicio"] <= evento["fecha"] <= semestre["fecha_fin"]:
        errores.append(
            f"La fecha debe estar dentro de tu semestre "
            f"({semestre['fecha_inicio']:%d/%m/%Y} – {semestre['fecha_fin']:%d/%m/%Y})."
        )
    return evento, errores

@core_bp.route("/evaluaciones")
def evaluaciones():
    semestre = obtener_semestre_actual(session["usuario_id"])
    return render_template(
        "core/evaluaciones.html",
        evaluaciones=listar_evaluaciones(session["usuario_id"],
                                         semestre["fecha_inicio"], semestre["fecha_fin"]),
    )

@core_bp.route("/evaluaciones/nueva", methods=["GET", "POST"])
def evaluacion_nueva():
    if not materias_del_horario(session["usuario_id"], semestre_id_actual()):
        flash("Primero agrega tus clases: las materias salen de tu horario.", "mistake")
        return redirect(url_for("core.horario"))

    if request.method == "GET":
        return mostrar_formulario_evaluacion({}, [], "Nueva evaluación")

    evento, errores = validar_formulario_evaluacion("Pendiente")
    if errores:
        return mostrar_formulario_evaluacion(request.form, errores, "Nueva evaluación", status=400)

    crear_evento(evento["materia"], evento["tipo"], evento["fecha"], evento["peso"],
                 evento["estado"], session["usuario_id"])
    flash("Evaluación registrada.", "success")
    return redirect(url_for("core.evaluaciones"))

@core_bp.route("/evaluaciones/<int:evento_id>/editar", methods=["GET", "POST"])
def evaluacion_editar(evento_id):
    existente = obtener_evaluacion(evento_id, session["usuario_id"])
    if not existente:
        flash("Esa evaluación no existe.", "mistake")
        return redirect(url_for("core.evaluaciones"))

    if request.method == "GET":
        datos = dict(existente, fecha=existente["fecha"].isoformat(), peso=str(existente["peso"]))
        return mostrar_formulario_evaluacion(datos, [], "Editar evaluación", editar=True)

    evento, errores = validar_formulario_evaluacion(request.form.get("estado"))
    if errores:
        return mostrar_formulario_evaluacion(request.form, errores, "Editar evaluación",
                                             editar=True, status=400)

    actualizar_evaluacion(evento_id, session["usuario_id"], evento["materia"], evento["tipo"],
                          evento["fecha"], evento["peso"], evento["estado"])
    flash("Evaluación actualizada.", "success")
    return redirect(url_for("core.evaluaciones"))

@core_bp.route("/evaluaciones/<int:evento_id>/eliminar", methods=["POST"])
def evaluacion_eliminar(evento_id):
    if not obtener_evaluacion(evento_id, session["usuario_id"]):
        flash("Esa evaluación no existe.", "mistake")
    else:
        eliminar_evaluacion(evento_id, session["usuario_id"])
        flash("Evaluación eliminada.", "success")
    return redirect(url_for("core.evaluaciones"))