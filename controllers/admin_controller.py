from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.arquetipo_model import listar_arquetipos, existe_arquetipo
from models.evento_academico_model import listar_eventos
from models.usuario_model import listar_usuarios, crear_usuario, existe_correo, listar_estudiantes_por_arquetipo, estudiante_de_arquetipo
from utils.validaciones import (
    validar_correo, validar_password, validar_rol, validar_tipo_evaluacion, validar_parametros,
    ROLES_PERMITIDOS
)
from models.parametro_model import obtener_parametros, actualizar_parametros
from models.tipo_evaluacion_model import (
    listar_tipos, obtener_tipo, existe_nombre_tipo, crear_tipo, actualizar_tipo
)
from utils.riesgo import reevaluar_todos
from utils.auth import exigir_rol
from datetime import date
from models.alerta_model import listar_alertas, crear_alerta
from models.tecnica_manejo_model import (
    listar_tecnica_por_arquetipo, tecnica_de_arquetipo, listar_tecnicas, existe_tecnica_en_arquetipo, crear_tecnica, obtener_tecnica, tecnica_en_uso, eliminar_tecnica
)
from utils.metricas import armar_metricas
from utils.validaciones import (
    validar_correo, validar_password, validar_rol, validar_tipo_evaluacion, validar_parametros,
    validar_duracion, ROLES_PERMITIDOS
)
from models.tecnica_manejo_model import (
    listar_tecnica_por_arquetipo, tecnica_de_arquetipo, listar_tecnicas, existe_tecnica_en_arquetipo,
    crear_tecnica, obtener_tecnica, tecnica_en_uso, eliminar_tecnica, actualizar_tecnica
)


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

#
@admin_bp.before_request
def proteger_admin():
    return exigir_rol("Administrador")

# Usuarios

def mostrar_formulario_usuario(datos, errores, status=200):
    return render_template(
        "admin/usuario_form.html",
        arquetipos=listar_arquetipos(),
        roles=ROLES_PERMITIDOS,
        datos=datos,
        errores=errores,
    ), status
    
@admin_bp.route('/usuarios')
def usuarios_lista():
    return render_template("admin/usuarios_lista.html", usuarios=listar_usuarios())


@admin_bp.route('/usuarios/nuevo', methods=['GET', 'POST'])
def usuarios_nuevo():
    if request.method == 'GET':
        return mostrar_formulario_usuario({}, [])
    
    nombre = request.form.get('nombre', '').strip()
    apellido = request.form.get('apellido', '').strip()
    password = request.form.get('password', '')
    rol = request.form.get('rol', '').strip()
    arquetipo_id = request.form.get('arquetipo_id') or None
    
    #Validacion de back.end del dato sensible correo y password
    correo, errores = validar_correo(request.form.get("correo"))
    errores += validar_password(password)
    errores += validar_rol(rol)
    
    if rol == "Administrador":
        arquetipo_id = None

    if not nombre or len(nombre) > 50:
        errores.append("El nombre es obligatorio y no puede superar los 50 caracteres.")
    
    if not apellido or len(apellido) > 50:
        errores.append("El apellido es obligatorio y no puede superar los 50 caracteres.")
        
    if arquetipo_id and not existe_arquetipo(arquetipo_id):
        errores.append("El arquetipo seleccionado no existe.")
    
    if not errores and existe_correo(correo):
        errores.append("El correo electrónico ya está registrado.")
    
    if errores:
        return mostrar_formulario_usuario(request.form, errores, status=400)
    
    crear_usuario(nombre, apellido, correo, password, rol, arquetipo_id)
    flash("Usuario creado exitosamente.", "success")
    return redirect(url_for('admin.usuarios_lista'))
    
@admin_bp.route("/eventos")
def eventos_lista():
    return render_template("admin/eventos_lista.html", eventos=listar_eventos())

#Alertas

def mostrar_formulario_alerta(datos, errores, status=200):
    arquetipo_id = datos.get("arquetipo_id")
    return render_template(
        "admin/alerta_form.html",
        arquetipos = listar_arquetipos(),
        estudiantes = listar_estudiantes_por_arquetipo(arquetipo_id) if arquetipo_id else [],
        tecnicas = listar_tecnica_por_arquetipo(arquetipo_id) if arquetipo_id else [],
        datos = datos,
        errores = errores,
    ), status
    
@admin_bp.route("/alertas")
def alertas_lista():
    return render_template("admin/alertas_lista.html", alertas=listar_alertas())

@admin_bp.route("/alertas/nueva", methods=["GET", "POST"])
def alerta_nueva():
    # # GET: si viene ?arquetipo_id=X en la URL, se cargan sus estudiantes y técnicas
    if request.method == "GET":
        return mostrar_formulario_alerta(request.args, [])
    
    arquetipo_id = request.form.get("arquetipo_id")
    usuario_id = request.form.get("usuario_id")
    tecnica_id = request.form.get("tecnica_id")
    mensaje = request.form.get("mensaje", "").strip()
    errores = []
    
    #Validacion back-end estudiante y tecnicas deben pertenecer al mismo arquetipo
    if not arquetipo_id or not existe_arquetipo(arquetipo_id):
        errores.append("Debe seleccionar un arquetipo valido.")
    else:
        if not usuario_id or not estudiante_de_arquetipo(usuario_id, arquetipo_id):
            errores.append("El estudiante no pertenece al arquetipo seleccionado.")
            
        if not tecnica_id or not tecnica_de_arquetipo(tecnica_id, arquetipo_id):
            errores.append("La técnica no corresponde al arquetipo seleccionado.")

    if not mensaje or len(mensaje) > 100:
        errores.append("El mensaje debe ser obligatorio y no puede superar los 100 caracteres.")
        
    if errores:
        return mostrar_formulario_alerta(request.form, errores, 400)
    
    crear_alerta(mensaje, date.today(), usuario_id, tecnica_id)
    flash("Alerta de seguimiento creada correctamente.", "success")
    return redirect(url_for("admin.alertas_lista"))
    
# Tecnica de manejo del estres (catalogo)
def mostrar_formulario_tecnica(datos, errores,status=200):
    return render_template(
        "admin/tecnica_form.html",
        arquetipos = listar_arquetipos(),
        datos = datos,
        errores = errores,
    ), status
    
@admin_bp.route("/tecnicas")
def tecnicas_lista():
    return render_template("admin/tecnica_lista.html", tecnicas=listar_tecnicas())


@admin_bp.route("/tecnica/nueva", methods=["GET", "POST"])
def tecnica_nueva():
    if request.method == "GET":
        return mostrar_formulario_tecnica({},[])
    
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion","").strip()
    arquetipo_id = request.form.get("arquetipo_id")
    duracion, errores_duracion = validar_duracion(request.form.get("duracion_min"))
    errores = errores_duracion
    
    if not nombre or len(nombre) > 50:
        errores.append("El nombre es obligatorio y no puede superar los 50 caracteres.")
    
    if not descripcion or len(descripcion) > 255:
        errores.append("La descripción es obligatoria y no puede superar los 255 caracteres.")
        
    if not arquetipo_id or not existe_arquetipo(arquetipo_id):
        errores.append("Debe seleccionar un arquetipo valido.")
    elif nombre and existe_tecnica_en_arquetipo(nombre, arquetipo_id):
        errores.append("Ya existe una técnica con ese nombre para este arquetipo.")
    
    if errores:
        return mostrar_formulario_tecnica(request.form, errores, 400)
    
    crear_tecnica(nombre, descripcion, arquetipo_id, duracion)
    flash("Técnica creada correctamente", "success")
    return redirect(url_for("admin.tecnicas_lista"))

@admin_bp.route("/tecnicas/<int:tecnica_id>/editar", methods=["GET", "POST"])
def tecnica_editar(tecnica_id):
    tecnica = obtener_tecnica(tecnica_id)
    if not tecnica:
        flash("La técnica no existe.", "mistake")
        return redirect(url_for("admin.tecnicas_lista"))

    if request.method == "GET":
        datos = {"descripcion": tecnica["descripcion"], "duracion_min": str(tecnica["duracion_min"])}
        return render_template("admin/tecnica_editar.html", tecnica=tecnica, datos=datos, errores=[])

    descripcion = request.form.get("descripcion", "").strip()
    duracion, errores = validar_duracion(request.form.get("duracion_min"))
    if not descripcion or len(descripcion) > 255:
        errores.append("La descripción es obligatoria y no puede superar los 255 caracteres.")
    if errores:
        return render_template("admin/tecnica_editar.html", tecnica=tecnica,
                               datos=request.form, errores=errores), 400

    actualizar_tecnica(tecnica_id, descripcion, duracion)
    flash("Técnica actualizada. Las sugerencias de horario de los estudiantes ya usan la nueva duración.", "success")
    return redirect(url_for("admin.tecnicas_lista"))

@admin_bp.route("/tecnicas/<int:tecnica_id>/eliminar", methods=["POST"])
def tecnica_eliminar(tecnica_id):
    tecnica = obtener_tecnica(tecnica_id)

    if not tecnica:
        flash("La técnica no existe.", "mistake")
    elif tecnica["es_predeterminada"]:
        flash("Las técnicas predeterminadas no se pueden eliminar.", "mistake")
    elif tecnica_en_uso(tecnica_id):
        flash("No se puede eliminar: la técnica ya está asignada en una alerta.", "mistake")
    else:
        eliminar_tecnica(tecnica_id)
        flash("Técnica eliminada correctamente.", "success")

    return redirect(url_for("admin.tecnicas_lista"))

# Tipos de evaluación: el admin define el peso que usa el core para calcular la carga
def mostrar_formulario_tipo(datos, errores, titulo, status=200):
    return render_template("admin/tipo_form.html", datos=datos, errores=errores,
                           titulo=titulo), status

def validar_formulario_tipo(excluir_id=None):
    tipo, errores = validar_tipo_evaluacion(request.form.get("nombre"), request.form.get("peso"))
    if tipo["nombre"] and existe_nombre_tipo(tipo["nombre"], excluir_id):
        errores.append("Ya existe un tipo de evaluación con ese nombre.")
    return tipo, errores

@admin_bp.route("/tipos")
def tipos_lista():
    return render_template("admin/tipos_lista.html", tipos=listar_tipos())

@admin_bp.route("/tipos/nuevo", methods=["GET", "POST"])
def tipo_nuevo():
    if request.method == "GET":
        return mostrar_formulario_tipo({}, [], "Nuevo tipo de evaluación")

    tipo, errores = validar_formulario_tipo()
    if errores:
        return mostrar_formulario_tipo(request.form, errores, "Nuevo tipo de evaluación", 400)

    crear_tipo(tipo["nombre"], tipo["peso"])
    flash("Tipo de evaluación creado. Los estudiantes ya pueden usarlo.", "success")
    return redirect(url_for("admin.tipos_lista"))

@admin_bp.route("/tipos/<int:tipo_id>/editar", methods=["GET", "POST"])
def tipo_editar(tipo_id):
    existente = obtener_tipo(tipo_id)
    if not existente:
        flash("Ese tipo de evaluación no existe.", "mistake")
        return redirect(url_for("admin.tipos_lista"))

    if request.method == "GET":
        datos = dict(existente, peso=str(existente["peso"]))
        return mostrar_formulario_tipo(datos, [], "Editar tipo de evaluación")

    tipo, errores = validar_formulario_tipo(excluir_id=tipo_id)
    if errores:
        return mostrar_formulario_tipo(request.form, errores, "Editar tipo de evaluación", 400)

    actualizar_tipo(tipo_id, tipo["nombre"], tipo["peso"])
    total = reevaluar_todos()
    flash(f"Tipo actualizado. Se recalculó el riesgo de {total} estudiante(s).", "success")
    return redirect(url_for("admin.tipos_lista"))

# Parámetros de riesgo: el admin define cómo clasifica el core
@admin_bp.route("/parametros", methods=["GET", "POST"])
def parametros():
    if request.method == "GET":
        return render_template("admin/parametros_form.html",
                               datos={k: str(v) for k, v in obtener_parametros().items()}, errores=[])

    p, errores = validar_parametros(
        request.form.get("umbral_carga_alta"), request.form.get("estres_medio_desde"),
        request.form.get("estres_alto_desde"), request.form.get("dias_ventana"),
    )
    if errores:
        return render_template("admin/parametros_form.html", datos=request.form, errores=errores), 400

    actualizar_parametros(p["umbral_carga_alta"], p["estres_medio_desde"],
                          p["estres_alto_desde"], p["dias_ventana"])
    total = reevaluar_todos()
    flash(f"Parámetros guardados. Se recalculó el riesgo de {total} estudiante(s).", "success")
    return redirect(url_for("admin.parametros"))

# Métricas: el admin ve el impacto de sus cambios en todos los estudiantes
@admin_bp.route("/metricas")
def metricas():
    return render_template("admin/metricas.html", m=armar_metricas())