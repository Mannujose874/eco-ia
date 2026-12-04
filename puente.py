"""
PUENTE CON MINECRAFT
--------------------
Conecta a ECO con un servidor real de Minecraft (Java Edition):

  1) Lee el archivo logs/latest.log del servidor (lo que va pasando en el juego).
  2) Detecta eventos con expresiones regulares (muertes, aldeanos asesinados, logros, chat).
  3) Los convierte en las MISMAS acciones del prototipo y se los pasa a ECO.
  4) ECO responde en el chat del juego usando RCON (comando /tellraw).
  5) Si escribes "eco" en el chat, platica contigo (módulo conversacion.py).
  6) Si escribes "eco cambia de motor", alterna entre el motor de reglas
     y el árbol entrenado (lo mismo que la tecla M en main.py).
  7) ECO también dice sus respuestas en voz alta (voz.py). Si escribes
     "eco cambia de voz", la prende o apaga (lo mismo que la tecla V).

Ejecuta:  python puente.py            (con el servidor encendido)
          python puente.py --consola  (sin RCON: las respuestas salen en la terminal)
"""

import json
import os
import re
import sys
import time

import voz
from asistente import Asistente
from conversacion import Conversacion

# ---------------- CONFIGURACIÓN (cámbiala a tus datos) ----------------
CARPETA_SERVIDOR = r"C:\servidor_minecraft"   # carpeta donde está server.jar
JUGADOR = "Mannujose874"                          # tu nombre de usuario en Minecraft
RCON_HOST = "127.0.0.1"
RCON_PUERTO = 25575
RCON_CLAVE = "eco123"                         # la misma que pusiste en server.properties
# ----------------------------------------------------------------------

COLOR_MC = {"amistoso": "green", "neutral": "aqua", "distante": "gold", "hostil": "red"}

# Logros de Minecraft (el registro siempre los escribe en inglés) -> acción de ECO
LOGROS = {
    "Best Friends Forever": "Domesticar un lobo",    # domesticar un animal
    "Hero of the Village": "Proteger a un aldeano",  # defender la aldea de una invasión
    "What a Deal!": "Ayudar a un aldeano",           # comerciar con un aldeano
}

# Frases con las que Minecraft anuncia una muerte del jugador
FRASES_MUERTE = (
    "was slain by", "was shot by", "was blown up by", "was killed", "was fireballed",
    "was pricked", "was impaled", "was squashed", "was poked", "was struck by lightning",
    "drowned", "blew up", "burned to death", "went up in flames", "tried to swim in lava",
    "hit the ground too hard", "fell", "starved to death", "suffocated", "froze to death",
    "withered away", "walked into", "experienced kinetic energy", "died",
)

# Expresiones regulares para reconocer cada tipo de línea del registro
RE_ALDEANO = re.compile(r"Villager .* died, message: '.*? was \w+ by (\w+)")
RE_LOGRO = re.compile(r"\]: (\w+) has (?:made the advancement|completed the challenge|reached the goal) \[(.+?)\]")
RE_CHAT = re.compile(r"\]: (?:\[Not Secure\] )?<(\w+)> (.*)")
RE_MUERTE = re.compile(r"\]: (\w+) (" + "|".join(re.escape(f) for f in FRASES_MUERTE) + r")\b")


def interpretar_linea(linea):
    """
    Traduce una línea del registro a un evento para ECO.
    Devuelve ("accion", nombre_accion), ("chat", mensaje) o None si no interesa.
    """
    m = RE_ALDEANO.search(linea)
    if m:
        return ("accion", "Atacar a un aldeano") if m.group(1) == JUGADOR else None

    m = RE_LOGRO.search(linea)
    if m:
        if m.group(1) == JUGADOR and m.group(2) in LOGROS:
            return ("accion", LOGROS[m.group(2)])
        return None

    m = RE_CHAT.search(linea)
    if m:
        return ("chat", m.group(2)) if m.group(1) == JUGADOR else None

    m = RE_MUERTE.search(linea)
    if m and m.group(1) == JUGADOR:
        return ("accion", "Morir")
    return None


class Chat:
    """Envía los mensajes de ECO al juego por RCON (o a la terminal en modo consola)."""

    def __init__(self, modo_consola):
        self.modo_consola = modo_consola
        self.rcon = None

    def decir(self, texto, nivel):
        if self.modo_consola:
            print(f"   [ECO/{nivel}] {texto}")
            return
        componente = [
            {"text": "[ECO] ", "color": COLOR_MC[nivel], "bold": True},
            {"text": texto, "color": "white"},
        ]
        comando = "tellraw " + JUGADOR + " " + json.dumps(componente, ensure_ascii=False)
        try:
            if self.rcon is None:
                from mcrcon import MCRcon
                self.rcon = MCRcon(RCON_HOST, RCON_CLAVE, port=RCON_PUERTO)
                self.rcon.connect()
            self.rcon.command(comando)
        except Exception as error:  # servidor apagado, clave incorrecta, etc.
            print(f"   (No pude enviar al juego: {error}) {texto}")
            self.rcon = None


def seguir_registro(ruta):
    """
    Lee el archivo como 'tail -f': empieza al final y entrega cada línea nueva.
    Si el servidor se reinicia y el archivo se hace más chico, vuelve a empezar.
    """
    while not os.path.exists(ruta):
        print(f"Esperando a que exista {ruta} ...")
        time.sleep(2)
    archivo = open(ruta, encoding="utf-8", errors="replace")
    archivo.seek(0, os.SEEK_END)
    while True:
        linea = archivo.readline()
        if linea:
            yield linea.rstrip("\n")
            continue
        if os.path.getsize(ruta) < archivo.tell():  # el servidor creó un registro nuevo
            archivo.close()
            archivo = open(ruta, encoding="utf-8", errors="replace")
        # "alimenta" la voz mientras espera, si no nunca avanza (ver voz.py)
        for _ in range(6):
            voz.actualizar()
            time.sleep(0.05)


def procesar(eco, conversacion, chat, evento):
    tipo, dato = evento
    if tipo == "accion":
        antes = eco.amistad
        mensaje = eco.procesar(dato)
        print(f"{dato:24} {eco.ultima_reaccion:13} amistad {antes} -> {eco.amistad} ({eco.nivel})")
        chat.decir(mensaje, eco.nivel)
        voz.hablar(mensaje)
    elif tipo == "chat" and "eco" in dato.lower():
        if "motor" in dato.lower():
            # Comando especial: alterna el motor de decisión (equivale a la tecla M)
            nuevo_motor = eco.cambiar_motor()
            print(f"Chat: {dato!r:30} -> motor cambiado a '{nuevo_motor}'")
            chat.decir(f"Listo, ahora decido con el motor: {nuevo_motor}.", eco.nivel)
            return
        if "voz" in dato.lower():
            # Comando especial: prende o apaga la voz (equivale a la tecla V)
            activa = voz.alternar()
            texto = f"Voz {'activada' if activa else 'desactivada'}."
            print(f"Chat: {dato!r:30} -> {texto}")
            chat.decir(texto, eco.nivel)
            voz.hablar(texto)
            return
        # El jugador le habla a ECO en el chat: conversación
        respuesta = conversacion.responder(dato)
        print(f"Chat: {dato!r:30} -> {eco.ultima_reaccion}")
        chat.decir(respuesta, eco.nivel)
        voz.hablar(respuesta)


def main():
    modo_consola = "--consola" in sys.argv
    ruta = os.path.join(CARPETA_SERVIDOR, "logs", "latest.log")
    eco = Asistente()
    conversacion = Conversacion(eco)
    chat = Chat(modo_consola)

    print(f"ECO escuchando a {JUGADOR} en {ruta}")
    print(f"Amistad actual: {eco.amistad}/100 ({eco.nivel}). Motor: {eco.motor}. Ctrl+C para salir.")
    print("Di 'eco cambia de motor' para alternar entre reglas y árbol entrenado.")
    print("Di 'eco cambia de voz' para prender o apagar la voz.\n")
    chat.decir(eco.saludo(), eco.nivel)
    voz.hablar(eco.saludo())

    try:
        for linea in seguir_registro(ruta):
            evento = interpretar_linea(linea)
            if evento:
                procesar(eco, conversacion, chat, evento)
    except KeyboardInterrupt:
        print("\nECO se desconectó. Progreso guardado en progreso.json")


if __name__ == "__main__":
    main()
