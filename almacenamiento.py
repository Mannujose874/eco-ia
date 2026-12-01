"""
MÓDULO: Almacenamiento
----------------------
Guarda y carga la amistad y el historial en un archivo JSON,
y registra la fecha/hora de cada acción con datetime.
"""

import json
import os
from datetime import datetime

ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progreso.json")


def crear_entrada(accion, tipo, reaccion, puntos, amistad):
    """Una línea del historial de comportamiento."""
    return {
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "accion": accion,
        "tipo": tipo,
        "reaccion": reaccion,
        "puntos": puntos,
        "amistad": amistad,
    }


def guardar(amistad, historial):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump({"amistad": amistad, "historial": historial}, f,
                  ensure_ascii=False, indent=2)


def cargar(amistad_inicial):
    """Si no hay partida guardada (o está dañada), empieza de cero."""
    if not os.path.exists(ARCHIVO):
        return amistad_inicial, []
    try:
        with open(ARCHIVO, encoding="utf-8") as f:
            datos = json.load(f)
        return datos["amistad"], datos["historial"]
    except (json.JSONDecodeError, KeyError):
        return amistad_inicial, []
