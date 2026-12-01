"""
MÓDULO: Evaluador de acciones
-----------------------------
1) Clasifica cada acción del jugador (positiva, negativa, neutral o muerte).
2) Usa un ÁRBOL DE DECISIÓN para elegir cómo reacciona ECO.

La reacción no depende solo de la acción, también del contexto:
  - el nivel de relación actual (amistoso, neutral, distante, hostil)
  - la FRECUENCIA de acciones malas y muertes recientes (Counter)
"""

from collections import Counter

# Tabla de acciones: tipo y puntos base de amistad (algoritmo de puntuación)
ACCIONES = {
    "Ayudar a un aldeano":   {"tipo": "positiva", "puntos": 10},
    "Proteger a un aldeano": {"tipo": "positiva", "puntos": 20},
    "Domesticar un lobo":    {"tipo": "positiva", "puntos": 5},
    "Minar piedra":          {"tipo": "neutral",  "puntos": 0},
    "Explorar una cueva":    {"tipo": "neutral",  "puntos": 0},
    "Atacar a un aldeano":   {"tipo": "negativa", "puntos": -20},
    "Destruir una casa":     {"tipo": "negativa", "puntos": -10},
    "Morir":                 {"tipo": "muerte",   "puntos": -5},
}

# Cuántas acciones recientes "recuerda" ECO para medir la frecuencia
MEMORIA_RECIENTE = 10


def clasificar(nombre_accion):
    """Devuelve el tipo y los puntos base de una acción."""
    datos = ACCIONES[nombre_accion]
    return datos["tipo"], datos["puntos"]


def contar_recientes(historial):
    """Cuenta los tipos de las últimas acciones (ej. cuántas malas, cuántas muertes)."""
    acciones = [e for e in historial if e["tipo"] != "chat"]  # el chat no cuenta como acción
    ultimas = acciones[-MEMORIA_RECIENTE:]
    return Counter(entrada["tipo"] for entrada in ultimas)


def decidir_reaccion(nombre_accion, nivel, historial):
    """
    ÁRBOL DE DECISIÓN.
    Recibe la acción, el nivel de relación y el historial (antes de esta acción).
    Devuelve (reaccion, puntos_finales).

    ¿Qué tipo de acción es?
    ├── Positiva
    │   ├── ¿Hizo 3+ cosas malas hace poco?  -> "desconfianza" (solo la mitad de puntos)
    │   ├── ¿La relación es hostil?           -> "sorpresa"
    │   └── En otro caso                      -> "aprobacion"
    ├── Negativa
    │   ├── ¿Ya hizo 2+ cosas malas hace poco? -> "desprecio" (castigo extra -5)
    │   ├── ¿La relación era amistosa?          -> "decepcion"
    │   └── En otro caso                        -> "enojo"
    ├── Muerte
    │   ├── ¿Ya murió 2+ veces hace poco?       -> "burla" (castigo extra -5)
    │   └── En otro caso                        -> "muerte"
    └── Neutral                                 -> "neutral"
    """
    tipo, puntos = clasificar(nombre_accion)
    recientes = contar_recientes(historial)
    malas = recientes["negativa"]
    muertes = recientes["muerte"]

    if tipo == "positiva":
        if malas >= 3:
            return "desconfianza", puntos // 2
        if nivel == "hostil":
            return "sorpresa", puntos
        return "aprobacion", puntos

    if tipo == "negativa":
        if malas >= 2:
            return "desprecio", puntos - 5
        if nivel == "amistoso":
            return "decepcion", puntos
        return "enojo", puntos

    if tipo == "muerte":
        if muertes >= 2:
            return "burla", puntos - 5
        return "muerte", puntos

    return "neutral", 0
