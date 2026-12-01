"""
MÓDULO: Sistema de personalidad
-------------------------------
- Mantiene la amistad entre 0 y 100.
- Convierte la amistad en un nivel de relación.
- Elige el diálogo de ECO según la reacción (usa random para no repetir siempre lo mismo).
"""

import random

AMISTAD_INICIAL = 50


def limitar(valor):
    """Evita que la amistad baje de 0 o pase de 100."""
    return max(0, min(100, valor))


def obtener_nivel(amistad):
    """4 niveles de relación según la amistad."""
    if amistad >= 75:
        return "amistoso"
    if amistad >= 50:
        return "neutral"
    if amistad >= 25:
        return "distante"
    return "hostil"


DIALOGOS = {
    "aprobacion": [
        "Bien hecho. No todos se detienen a ayudar a los demás.",
        "Eso estuvo bien. Tal vez sí valga la pena acompañarte.",
        "Mira nada más, sí sabes hacer algo útil.",
    ],
    "sorpresa": [
        "¿Hiciste algo bueno? Lo voy a anotar, porque nadie me lo va a creer.",
        "Hmm. Un acto decente. No cambia mucho, pero lo vi.",
        "No sé qué te pasó, pero sigue así.",
    ],
    "desconfianza": [
        "Ayudar después de todo lo que hiciste no borra nada. Pero te escucho.",
        "Qué conveniente que ahora seas amable. No me convences.",
        "Un gesto no arregla tu historial. Sigue intentando.",
    ],
    "decepcion": [
        "¿En serio? Pensé que eras diferente.",
        "No puedo justificar eso. Empiezo a dudar de ti.",
        "Esperaba más de ti. Mucho más.",
    ],
    "enojo": [
        "Eso fue innecesario. Y lo sabes.",
        "Los aldeanos no te hicieron nada. Lo recordaré.",
        "Otra decisión brillante. Qué orgullo.",
    ],
    "desprecio": [
        "Ya ni me sorprende. Eres exactamente lo que pensaba.",
        "Dejaré de fingir que esperaba algo de ti.",
        "Si pudiera elegir a otro jugador, ya lo habría hecho.",
    ],
    "muerte": [
        "Moriste. Fascinante. ¿Viste la lava o fue un abrazo voluntario?",
        "Para la próxima, intenta no morir. Es un buen consejo general.",
        "Reapareciendo... otra vez. Yo te espero aquí.",
    ],
    "burla": [
        "¿Otra vez muerto? Empiezo a pensar que es tu estrategia.",
        "Llevo la cuenta de tus muertes. Mejor que no la veas.",
        "Los zombis ya te reconocen. Eso no es un logro.",
    ],
    "neutral": [
        "Piedra. Qué emocionante.",
        "Sigue. Te estoy observando.",
        "Nada que comentar. Por ahora.",
    ],
}

SALUDOS = {
    "amistoso": "Me alegra verte. De verdad.",
    "neutral":  "Soy ECO. Observaré lo que haces y juzgaré en consecuencia.",
    "distante": "Ah, eres tú. Intenta no decepcionarme hoy.",
    "hostil":   "Otra vez tú. No esperes nada amable de mi parte.",
}


def elegir_dialogo(reaccion):
    """Selecciona aleatoriamente una frase de la reacción."""
    return random.choice(DIALOGOS[reaccion])
