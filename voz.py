"""
MODULO: Voz de ECO
-------------------
ECO dice sus frases en voz alta con el motor de voz de Windows
(pyttsx3, sobre SAPI). El motor vive una sola vez, en el hilo
principal, y se "alimenta" llamando a actualizar() en cada vuelta del
bucle principal (de main.py o de puente.py).

Por que asi: crear el motor desde un hilo de fondo, o crearlo varias
veces seguidas (aunque sea en hilos nuevos), se queda mudo despues de
un par de frases en Windows (bug conocido de pyttsx3 con SAPI5). Con
un solo motor de verdad, manejado por fuera con startLoop/iterate (la
forma oficial de usar pyttsx3 dentro de otro bucle, como el de
Pygame), no hay motores repetidos que se puedan quedar mudos.
"""

import pyttsx3

ACTIVA = True
_motor = None


def _voz_en_espanol(motor):
    """Busca una voz en español instalada en Windows; si no hay, usa la de por defecto."""
    for voz in motor.getProperty("voices"):
        if "spanish" in voz.name.lower() or "es-es" in voz.id.lower() or "es_es" in voz.id.lower():
            return voz.id
    return None


def _obtener_motor():
    global _motor
    if _motor is None:
        _motor = pyttsx3.init()
        voz_es = _voz_en_espanol(_motor)
        if voz_es:
            _motor.setProperty("voice", voz_es)
        _motor.setProperty("rate", 175)
        _motor.startLoop(False)  # modo "yo lo alimento a mano" (ver actualizar())
    return _motor


def hablar(texto):
    """Encola una frase para que ECO la diga en voz alta (no bloquea)."""
    if ACTIVA and texto:
        _obtener_motor().say(texto)


def actualizar():
    """Avanza la voz un poco. Hay que llamarla seguido (cada vuelta del bucle principal)."""
    _obtener_motor().iterate()


def alternar():
    """Prende o apaga la voz. Al apagarla, corta lo que esté diciendo."""
    global ACTIVA
    ACTIVA = not ACTIVA
    if not ACTIVA:
        _obtener_motor().stop()
    return ACTIVA
