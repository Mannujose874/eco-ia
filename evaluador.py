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


def arbol_de_decision(tipo, nivel, malas, muertes):
    """
    ÁRBOL DE DECISIÓN puro: solo las caracteristicas, sin tocar el historial.
    Recibe el tipo de acción, el nivel de relación y cuántas acciones malas
    y muertes hay entre las recientes. Devuelve el nombre de la reacción.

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

    Separado de decidir_reaccion() para poder reusarlo como generador de
    ejemplos de entrenamiento del árbol entrenado (ver arbol_entrenado.py).
    """
    if tipo == "positiva":
        if malas >= 3:
            return "desconfianza"
        if nivel == "hostil":
            return "sorpresa"
        return "aprobacion"

    if tipo == "negativa":
        if malas >= 2:
            return "desprecio"
        if nivel == "amistoso":
            return "decepcion"
        return "enojo"

    if tipo == "muerte":
        if muertes >= 2:
            return "burla"
        return "muerte"

    return "neutral"


def aplicar_modificador(reaccion, puntos_base):
    """Ajusta los puntos base según la reacción (desconfianza, desprecio y burla castigan extra)."""
    if reaccion == "desconfianza":
        return puntos_base // 2
    if reaccion in ("desprecio", "burla"):
        return puntos_base - 5
    return puntos_base


def decidir_reaccion(nombre_accion, nivel, historial):
    """Motor de reglas: clasifica, mira el historial reciente y aplica el árbol de decisión."""
    tipo, puntos_base = clasificar(nombre_accion)
    recientes = contar_recientes(historial)
    malas = recientes["negativa"]
    muertes = recientes["muerte"]

    reaccion = arbol_de_decision(tipo, nivel, malas, muertes)
    puntos = aplicar_modificador(reaccion, puntos_base)
    return reaccion, puntos
