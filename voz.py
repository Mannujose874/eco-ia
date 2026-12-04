"""
MODULO: Voz de ECO
-------------------
Convierte el texto de ECO en audio usando el motor de voz de Windows
(pyttsx3, sobre SAPI). Las frases se encolan y las dice un solo hilo
en segundo plano, para no congelar la ventana de Pygame y para que
no se encimen dos frases si llegan muy seguidas.
"""

import queue
import threading

import pyttsx3

ACTIVA = True
_cola = queue.Queue()


def _voz_en_espanol(motor):
    """Busca una voz en español instalada en Windows; si no hay, usa la de por defecto."""
    for voz in motor.getProperty("voices"):
        if "spanish" in voz.name.lower() or "es-es" in voz.id.lower() or "es_es" in voz.id.lower():
            return voz.id
    return None


def _trabajador():
    motor = pyttsx3.init()
    voz_es = _voz_en_espanol(motor)
    if voz_es:
        motor.setProperty("voice", voz_es)
    motor.setProperty("rate", 175)
    while True:
        texto = _cola.get()
        motor.say(texto)
        motor.runAndWait()


threading.Thread(target=_trabajador, daemon=True).start()


def hablar(texto):
    """Encola una frase para que ECO la diga en voz alta."""
    if ACTIVA and texto:
        _cola.put(texto)


def alternar():
    """Prende o apaga la voz. Al apagarla, descarta lo que faltaba por decir."""
    global ACTIVA
    ACTIVA = not ACTIVA
    if not ACTIVA:
        with _cola.mutex:
            _cola.queue.clear()
    return ACTIVA
