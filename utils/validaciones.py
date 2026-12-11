import re # esto es para poder usar expresiones regulares
from datetime import date, datetime

PATRON_CORREO = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$") # expresion regular para validar correos    
ROLES_PERMITIDOS = ("Administrador","Estudiante")

PESO_MIN = 0.5
PESO_MAX = 10

ESTADOS_EVENTO = ("Pendiente", "En progreso", "Completado")
DIAS_MAXIMOS = 180

NIVEL_ESTRES_MIN = 1
NIVEL_ESTRES_MAX = 10

DIAS_SEMANA ={1:"Lunes", 2:"Martes", 3:"Miercoles", 4:"Jueves", 5:"Viernes", 6:"Sabado", 7:"Domingo"}

CAUSAS_ESTRES = ("Carga académica", "Exámenes", "Falta de sueño",
                 "Problemas personales", "Situación económica", "Otro")

DURACION_MIN = 5
DURACION_MAX = 240


def validar_correo(correo):
    errores = []
    correo = (correo or "").strip().lower()
    
    if not correo:
        errores.append("El correo no puede estar vacío.")
    elif len(correo) > 100:
        errores.append("El correo no puede tener más de 100 caracteres.")
    elif not PATRON_CORREO.match(correo):
        errores.append("El correo no tiene un formato válido.")
    return correo, errores

def validar_password(password):
    errores = []
    password = password or ""
    
    if len(password) < 8:
        errores.append("La contraseña debe tener al menos 8 caracteres.")
    if not re.search(r"[A-Z]", password): # re.search busca un patrón en la cadena, en este caso busca una letra mayúscula
        errores.append("La contraseña debe contener al menos una letra mayúscula.")
    if not re.search(r"[a-z]", password):
        errores.append("La contraseña debe contener al menos una letra minúscula.")
    if not re.search(r"\d", password):
        errores.append("La contraseña debe contener al menos un número.")
    return errores

def validar_rol(rol):
    if rol not in ROLES_PERMITIDOS:
        return ["El rol seleccionado no es válido."]
    return []

def validar_evento(materia, tipo_id, fecha, estado):
    errores = []

    materia = (materia or "").strip()
    if not materia or len(materia) > 20:
        errores.append("La materia es obligatoria y no puede superar los 20 caracteres.")

    try:
        tipo_id = int(tipo_id)
    except (TypeError, ValueError):
        tipo_id = None
        errores.append("Selecciona un tipo de evaluación.")

    try:
        fecha = datetime.strptime(fecha or "", "%Y-%m-%d").date()
    except ValueError:
        errores.append("La fecha no tiene un formato válido (YYYY-MM-DD).")
        fecha = None

    if estado not in ESTADOS_EVENTO:
        errores.append("El estado del evento no es válido.")

    return {"materia": materia, "tipo_id": tipo_id, "fecha": fecha, "estado": estado}, errores
    
def validar_nivel_estres(nivel):
    try:
        nivel = int(nivel)
    except (TypeError, ValueError):
        return None, ["El nivel de estrés debe ser un número entero."]
    if not NIVEL_ESTRES_MIN <= nivel <= NIVEL_ESTRES_MAX:
        return nivel, [f"El nivel de estrés debe estar entre {NIVEL_ESTRES_MIN} y {NIVEL_ESTRES_MAX}."]
    
    return nivel, []

def validar_clase(materia, dia, hora_inicio, hora_fin):
    errores = []
    
    materia = (materia or "").strip()
    if not materia or len(materia) > 20:
        errores.append("La materia es obligatoria y no puede superar los 20 caracteres.")
    
    try:
        dia = int(dia)
    except (TypeError, ValueError):
        dia = None
    if dia not in DIAS_SEMANA:
        errores.append("Selecciona un día válido.")
        
    try:
        inicio = datetime.strptime(hora_inicio or "", "%H:%M").time()
        fin = datetime.strptime(hora_fin or "", "%H:%M").time()
        if fin <= inicio:
            errores.append("La hora de fin debe ser posterior a la de inicio.")
    except ValueError:
        inicio = fin = None
        errores.append("Las horas deben tener el formato HH:MM.")
    
    return {"materia":materia, "dia": dia, "hora_inicio":inicio, "hora_fin":fin}, errores

def validar_semestre(nombre, fecha_inicio, fecha_fin):
    errores = []

    nombre = (nombre or "").strip()
    if not nombre:
        errores.append("El nombre del semestre es obligatorio.")
    elif len(nombre) > 20:
        errores.append("El nombre no puede tener más de 20 caracteres.")

    inicio = fin = None
    try:
        inicio = datetime.strptime(fecha_inicio or "", "%Y-%m-%d").date()
    except ValueError:
        errores.append("La fecha de inicio no es válida.")
    try:
        fin = datetime.strptime(fecha_fin or "", "%Y-%m-%d").date()
    except ValueError:
        errores.append("La fecha de fin no es válida.")

    if inicio and fin:
        dias = (fin - inicio).days
        if dias <= 0:
            errores.append("La fecha de fin debe ser posterior a la de inicio.")
        elif dias < 56 or dias > 182:
            errores.append("El semestre debe durar entre 2 y 6 meses.")
        if fin < date.today():
            errores.append("Ese semestre ya terminó.")

    return {"nombre": nombre, "fecha_inicio": inicio, "fecha_fin": fin}, errores


def validar_checkin(nivel, causa):
    nivel, errores = validar_nivel_estres(nivel)
    
    causa = (causa or "").strip()
    if causa and causa not in CAUSAS_ESTRES:
        errores.append("La causa de estrés no es válida.")
        
    return {"nivel": nivel, "causa": causa or None}, errores

def validar_tipo_evaluacion(nombre, peso):
    errores = []

    nombre = (nombre or "").strip()
    if not nombre or len(nombre) > 20:
        errores.append("El nombre es obligatorio y no puede superar los 20 caracteres.")

    try:
        peso = float(peso)
    except (TypeError, ValueError):
        peso = None
        errores.append("El peso debe ser un número.")

    if peso is not None and not PESO_MIN <= peso <= PESO_MAX:
        errores.append(f"El peso debe estar entre {PESO_MIN} y {PESO_MAX}.")

    return {"nombre": nombre, "peso": peso}, errores

def validar_parametros(umbral, medio, alto, dias):
    errores = []

    def numero(valor, nombre):
        try:
            return float(valor)
        except (TypeError, ValueError):
            errores.append(f"{nombre} debe ser un número.")
            return None

    umbral = numero(umbral, "El umbral de carga alta")
    medio = numero(medio, "El inicio de estrés medio")
    alto = numero(alto, "El inicio de estrés alto")

    try:
        dias = int(dias)
    except (TypeError, ValueError):
        dias = None
        errores.append("Los días de la ventana deben ser un número entero.")

    if umbral is not None and not 1 <= umbral <= 30:
        errores.append("El umbral de carga alta debe estar entre 1 y 30.")
    for valor, nombre in ((medio, "estrés medio"), (alto, "estrés alto")):
        if valor is not None and not 1 <= valor <= 10:
            errores.append(f"El inicio de {nombre} debe estar entre 1 y 10.")
    if medio is not None and alto is not None and medio >= alto:
        errores.append("El estrés medio debe empezar antes que el estrés alto.")
    if dias is not None and not 3 <= dias <= 14:
        errores.append("La ventana debe ser de 3 a 14 días.")

    return {"umbral_carga_alta": umbral, "estres_medio_desde": medio,
            "estres_alto_desde": alto, "dias_ventana": dias}, errores
    
def validar_duracion(duracion):
    try:
        duracion = int(duracion)
    except (TypeError, ValueError):
        return None, ["La duración debe ser un número entero de minutos."]
    if not DURACION_MIN <= duracion <= DURACION_MAX:
        return duracion, [f"La duración debe estar entre {DURACION_MIN} y {DURACION_MAX} minutos."]
    return duracion, []