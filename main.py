"""
MÓDULO: Interfaz (Pygame)
-------------------------
Ejecuta:  python main.py

- Clic en una acción de la derecha para simular lo que hace el jugador.
- ECO reacciona, cambia su amistad, su color y su cara.
- Escribe abajo y presiona Enter para platicar con ECO.
- Tecla F5: reiniciar la partida.
- Tecla M: cambiar entre el motor de reglas y el árbol entrenado (sklearn).
- Tecla V: prender o apagar la voz de ECO.
"""

import math
import sys

import pygame

import voz
from asistente import Asistente
from conversacion import Conversacion
from evaluador import ACCIONES

ANCHO, ALTO = 1000, 700
FONDO = (22, 24, 31)
PANEL = (34, 37, 47)
TEXTO = (230, 232, 238)
TEXTO_SUAVE = (150, 155, 170)

COLOR_NIVEL = {
    "amistoso": (80, 200, 120),
    "neutral":  (90, 160, 230),
    "distante": (230, 170, 60),
    "hostil":   (220, 70, 70),
}
COLOR_TIPO = {
    "positiva": (80, 200, 120),
    "neutral":  (140, 145, 160),
    "negativa": (220, 70, 70),
    "muerte":   (170, 100, 220),
    "chat":     (100, 180, 220),
}


def envolver_texto(texto, fuente, ancho_max):
    """Parte un texto largo en varias líneas que quepan en el ancho."""
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if fuente.size(prueba)[0] <= ancho_max:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


class Boton:
    def __init__(self, x, y, ancho, alto, accion):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.accion = accion
        self.tipo = ACCIONES[accion]["tipo"]
        self.puntos = ACCIONES[accion]["puntos"]

    def dibujar(self, pantalla, fuente, fuente_chica, mouse):
        color = COLOR_TIPO[self.tipo]
        encima = self.rect.collidepoint(mouse)
        pygame.draw.rect(pantalla, (48, 52, 66) if encima else PANEL, self.rect, border_radius=8)
        pygame.draw.rect(pantalla, color, (self.rect.x, self.rect.y, 6, self.rect.h),
                         border_top_left_radius=8, border_bottom_left_radius=8)
        pantalla.blit(fuente.render(self.accion, True, TEXTO), (self.rect.x + 18, self.rect.y + 9))
        etiqueta = f"{self.tipo}  {self.puntos:+d}"
        pantalla.blit(fuente_chica.render(etiqueta, True, color), (self.rect.x + 18, self.rect.y + 32))


def dibujar_eco(pantalla, centro, nivel, tiempo):
    """ECO es un orbe; su color y sus ojos cambian según la relación."""
    color = COLOR_NIVEL[nivel]
    x, y = centro
    pulso = 4 * math.sin(tiempo * 2)
    radio = int(70 + pulso)

    for i in range(4, 0, -1):  # brillo
        brillo = pygame.Surface((radio * 4, radio * 4), pygame.SRCALPHA)
        pygame.draw.circle(brillo, (*color, 18), (radio * 2, radio * 2), radio + i * 12)
        pantalla.blit(brillo, (x - radio * 2, y - radio * 2))
    pygame.draw.circle(pantalla, color, centro, radio)
    pygame.draw.circle(pantalla, FONDO, centro, radio - 6, 3)

    ojo_izq, ojo_der = (x - 24, y - 8), (x + 24, y - 8)
    negro = (20, 20, 25)
    if nivel == "amistoso":      # ojos felices
        for ox, oy in (ojo_izq, ojo_der):
            pygame.draw.arc(pantalla, negro, (ox - 12, oy - 6, 24, 20), 0, math.pi, 5)
    elif nivel == "neutral":     # ojos redondos
        for ojo in (ojo_izq, ojo_der):
            pygame.draw.circle(pantalla, negro, ojo, 9)
    elif nivel == "distante":    # ojos aburridos
        for ox, oy in (ojo_izq, ojo_der):
            pygame.draw.rect(pantalla, negro, (ox - 12, oy - 2, 24, 7), border_radius=3)
    else:                        # hostil: cejas enojadas
        for ojo in (ojo_izq, ojo_der):
            pygame.draw.circle(pantalla, negro, ojo, 7)
        pygame.draw.line(pantalla, negro, (x - 40, y - 30), (x - 12, y - 18), 6)
        pygame.draw.line(pantalla, negro, (x + 40, y - 30), (x + 12, y - 18), 6)


def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("ECO - Asistente de comportamiento adaptativo")
    reloj = pygame.time.Clock()

    f_titulo = pygame.font.SysFont(None, 34)
    f_normal = pygame.font.SysFont(None, 25)
    f_chica = pygame.font.SysFont(None, 20)

    eco = Asistente()
    conversacion = Conversacion(eco)
    voz.hablar(eco.mensaje)
    texto_chat = ""
    botones = [Boton(610, 80 + i * 62, 360, 54, accion) for i, accion in enumerate(ACCIONES)]
    tiempo = 0.0

    while True:
        tiempo += reloj.tick(60) / 1000
        voz.actualizar()
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                for boton in botones:
                    if boton.rect.collidepoint(evento.pos):
                        eco.procesar(boton.accion)
                        voz.hablar(eco.mensaje)
            if evento.type == pygame.TEXTINPUT and len(texto_chat) < 70:
                texto_chat += evento.text
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_BACKSPACE:
                    texto_chat = texto_chat[:-1]
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and texto_chat.strip():
                    respuesta = conversacion.responder(texto_chat)
                    voz.hablar(respuesta)
                    texto_chat = ""
                elif evento.key == pygame.K_F5:
                    eco.reiniciar()
                    voz.hablar(eco.mensaje)
                elif evento.key == pygame.K_m:
                    eco.cambiar_motor()
                elif evento.key == pygame.K_v:
                    voz.alternar()

        dibujar_pantalla(pantalla, eco, botones, tiempo, mouse, f_titulo, f_normal, f_chica, texto_chat)
        pygame.display.flip()


def dibujar_pantalla(pantalla, eco, botones, tiempo, mouse, f_titulo, f_normal, f_chica, texto_chat=""):
    pantalla.fill(FONDO)
    nivel = eco.nivel
    color = COLOR_NIVEL[nivel]

    pantalla.blit(f_titulo.render("ECO", True, color), (40, 28))
    pantalla.blit(f_chica.render("Asistente de comportamiento adaptativo", True, TEXTO_SUAVE), (100, 36))
    estado_voz = "encendida" if voz.ACTIVA else "apagada"
    pantalla.blit(f_chica.render(
        f"Motor: {eco.motor}  (M para cambiar)   ·   Voz: {estado_voz}  (V)", True, TEXTO_SUAVE), (100, 56))
    pantalla.blit(f_normal.render("Acciones del jugador", True, TEXTO), (610, 46))

    # Orbe y globo de diálogo
    dibujar_eco(pantalla, (140, 190), nivel, tiempo)
    globo = pygame.Rect(250, 100, 320, 180)
    pygame.draw.rect(pantalla, PANEL, globo, border_radius=12)
    pygame.draw.polygon(pantalla, PANEL, [(250, 175), (230, 190), (250, 205)])
    if eco.ultima_reaccion:
        pantalla.blit(f_chica.render(f"reacción: {eco.ultima_reaccion}", True, color), (268, 114))
    for i, linea in enumerate(envolver_texto(eco.mensaje, f_normal, 285)):
        pantalla.blit(f_normal.render(linea, True, TEXTO), (268, 142 + i * 26))

    # Barra de amistad
    pantalla.blit(f_normal.render(f"Amistad: {eco.amistad}/100  ·  Relación: {nivel}", True, TEXTO), (40, 312))
    pygame.draw.rect(pantalla, PANEL, (40, 340, 530, 22), border_radius=11)
    if eco.amistad > 0:
        pygame.draw.rect(pantalla, color, (40, 340, int(530 * eco.amistad / 100), 22), border_radius=11)
    for limite in (25, 50, 75):
        xl = 40 + int(530 * limite / 100)
        pygame.draw.line(pantalla, FONDO, (xl, 340), (xl, 361), 2)

    # Estadísticas (Counter)
    stats = eco.estadisticas()
    texto_stats = (f"Buenas: {stats['positiva']}   Malas: {stats['negativa']}   "
                   f"Neutrales: {stats['neutral']}   Muertes: {stats['muerte']}")
    pantalla.blit(f_chica.render(texto_stats, True, TEXTO_SUAVE), (40, 374))

    # Historial
    panel = pygame.Rect(40, 404, 530, 206)
    pygame.draw.rect(pantalla, PANEL, panel, border_radius=10)
    pantalla.blit(f_normal.render("Historial", True, TEXTO), (56, 416))
    for i, e in enumerate(reversed(eco.historial[-7:])):
        y = 446 + i * 23
        hora = e["fecha"][11:]
        pantalla.blit(f_chica.render(hora, True, TEXTO_SUAVE), (56, y))
        pantalla.blit(f_chica.render(e["accion"], True, TEXTO), (130, y))
        pantalla.blit(f_chica.render(f"{e['puntos']:+d}", True, COLOR_TIPO[e["tipo"]]), (330, y))
        pantalla.blit(f_chica.render(f"{e['reaccion']}  ->  {e['amistad']}", True, TEXTO_SUAVE), (380, y))

    for boton in botones:
        boton.dibujar(pantalla, f_normal, f_chica, mouse)
    pantalla.blit(f_chica.render("F5: reiniciar partida   M: cambiar motor   V: silenciar", True, TEXTO_SUAVE), (610, 600))

    # Caja de chat
    caja = pygame.Rect(40, 630, 930, 44)
    pygame.draw.rect(pantalla, PANEL, caja, border_radius=10)
    pygame.draw.rect(pantalla, color, caja, 2, border_radius=10)
    if texto_chat:
        cursor = "|" if int(tiempo * 2) % 2 == 0 else ""
        pantalla.blit(f_normal.render(texto_chat + cursor, True, TEXTO), (56, 643))
    else:
        ayuda = "Escribe a ECO y presiona Enter... (ej. por qué me odias, cuántas veces he muerto, dame un consejo)"
        pantalla.blit(f_chica.render(ayuda, True, TEXTO_SUAVE), (56, 645))


if __name__ == "__main__":
    main()
