"""
MODULO: Selector de motor
--------------------------
ECO puede decidir sus reacciones con dos motores intercambiables:
  - "reglas":    evaluador.py (arbol de decision escrito a mano)
  - "entrenado": arbol_entrenado.py (arbol de decision con sklearn)

Ambos reciben lo mismo (accion, nivel, historial) y devuelven lo
mismo (reaccion, puntos), asi que el resto del programa no necesita
saber cual de los dos esta decidiendo.
"""

import arbol_entrenado
import evaluador

MOTORES = ("reglas", "entrenado")


def decidir(motor, nombre_accion, nivel, historial):
    if motor == "entrenado":
        return arbol_entrenado.decidir_entrenado(nombre_accion, nivel, historial)
    return evaluador.decidir_reaccion(nombre_accion, nivel, historial)


def siguiente(motor_actual):
    """Alterna entre 'reglas' y 'entrenado'."""
    indice = MOTORES.index(motor_actual)
    return MOTORES[(indice + 1) % len(MOTORES)]
