from collections import Counter
# Cada opcion suma un punto al arquetipo indicado (ids de la tabla arquetipo):
# 1. Introspectivo 2. Kinestesico 3. Creador 4. Analítico 5 Social

Preguntas = [
    {
        "texto": "Cuando tienes muchos deberes acumulados, ¿Qué te ayuda más a calmarte?",
        "opciones":[
            {"texto":"Quedarme en silencio, ordenar mis pensamientos o escribir", "arquetipo_id":1},
            {"texto": "Salir a caminar, correr o hacer ejercicio", "arquetipo_id":2},
            {"texto":"Dibujar, escuchar o tocar música, hacer algo con las manos", "arquetipo_id":3},
            {"texto": "Hacer una lista de pendientes y planificar","arquetipo_id":4},
            {"texto":"Hablar con un amigo o familiar","arquetipo_id":5},
        ],
    },
    {
        "texto":"Después de un examen difícil, normalmente...",
        "opciones":[
            {"texto":"Necesito estar solo un rato","arquetipo_id":1},
            {"texto":"Necesito moverme, no puedo quedarme quieto", "arquetipo_id":2},
            {"texto":"Me distraigo con algo creativo","arquetipo_id":3},
            {"texto":"Reviso qué salió mal y cómo mejorar","arquetipo_id":4},
            {"texto":"Lo comento con mis compañeros","arquetipo_id":5},
        ],
    },
    {
        "texto":"¿Qué es lo que más te estresa?",
        "opciones":[
            {"texto":"El ruido y no tener tiempo para mí","arquetipo_id":1},
            {"texto":"Pasar mucho tiempo sentado","arquetipo_id":2},
            {"texto":"La rutina y no poder expresarme","arquetipo_id":3},
            {"texto":"La incertidumbre y el desorden","arquetipo_id":4},
            {"texto":"Sentirme solo con mis problemas","arquetipo_id":5},
        ],
    },
    {
        "texto":"Un fin de semana ideal para descansar sería...",
        "opciones":[
            {"texto":"Leer, meditar o estar en un lugar tranquilo","arquetipo_id":1},
            {"texto":"Hacer deporte o una actividad al aire libre","arquetipo_id":2},
            {"texto":"Un proyecto personal:arte, música o cocina","arquetipo_id":3},
            {"texto":"Organizar mi semana y adelantar pendientes","arquetipo_id":4},
            {"texto":"Salir con amigos o reunirme con mi familia","arquetipo_id":5},
        ],
    },
    {
        "texto":"¿Con cuál frase te identificas más?",
        "opciones":[
            {"texto":"Necesito silencio para pensar con claridad","arquetipo_id":1},
            {"texto":"Mi cuerpo me pide moverme cuando estoy tenso","arquetipo_id":2},
            {"texto":"Crear algo me ayuda a soltar lo que siento","arquetipo_id":3},
            {"texto":"Si tengo un plan, me siento tranquilo","arquetipo_id":4},
            {"texto":"Hablarlo con alguien me quita un peso de encima","arquetipo_id":5},
        ],
    },
]

def calcular_arquetipo(formulario):
    """Validar las respuestas y delve (arquetipo_id, errores)."""
    errores = []
    votos = []
    
    for i, pregunta in enumerate(Preguntas):
        valor = formulario.get(f"p{i}","")
        # isdigit() rechaza vacío, letras y negativos
        if not valor.isdigit() or int(valor) >= len(pregunta["opciones"]):
            errores.append(f"Responde la pregunta {i + 1}.")
        else:
            votos.append(pregunta["opciones"][int(valor)]["arquetipo_id"])
            
    if errores:
        return None, errores
    conteo = Counter(votos)
    maximo = max(conteo.values()) #ej. [2:3,4:1, 5:1]
    empatados = [a for a, n in conteo.items() if n  == maximo]
    
    # Desempate: gana lo que eligió en la última pregunta ("con cuáñ te identificas más")
    if votos[-1] in empatados:
        return votos[-1], []
    return min(empatados), []