from datetime import datetime, timedelta
from utils.validaciones import DIAS_SEMANA

INICIO_DIA = 7 * 60      # 07:00 en minutos
FIN_DIA = 22 * 60        # 22:00 en minutos


def minutos(hora):
    """'07:30' → 450"""
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


def formato(total):
    """450 → '07:30'"""
    return f"{total // 60:02d}:{total % 60:02d}"


def bloques_libres(clases_del_dia, desde):
    """Huecos libres entre clases, desde 'desde' (en minutos) hasta las 22:00."""
    bloques = []
    cursor = max(INICIO_DIA, desde)
    for c in sorted(clases_del_dia, key=lambda c: minutos(c["hora_inicio"])):
        inicio, fin = minutos(c["hora_inicio"]), minutos(c["hora_fin"])
        if inicio > cursor:
            bloques.append((cursor, inicio))
        cursor = max(cursor, fin)
    if cursor < FIN_DIA:
        bloques.append((cursor, FIN_DIA))
    return bloques


def sugerir_momento(horario, duracion, semestre, dias=7, ahora=None):
    """Primer hueco libre donde quepa la técnica, buscando desde ahora hasta 'dias' días."""
    ahora = ahora or datetime.now()
    for i in range(dias):
        fecha = ahora.date() + timedelta(days=i)
        en_semestre = semestre["fecha_inicio"] <= fecha <= semestre["fecha_fin"]
        clases = [c for c in horario if c["dia_semana"] == fecha.isoweekday()] if en_semestre else []
        desde = ahora.hour * 60 + ahora.minute if i == 0 else INICIO_DIA

        for inicio, fin in bloques_libres(clases, desde):
            if fin - inicio >= duracion:
                if i == 0:
                    dia = "Hoy"
                elif i == 1:
                    dia = "Mañana"
                else:
                    dia = f"El {DIAS_SEMANA[fecha.isoweekday()].lower()} {fecha:%d/%m}"
                return {"dia": dia, "inicio": formato(inicio), "fin": formato(fin)}
    return None