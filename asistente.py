"""
MÓDULO: Asistente ECO
---------------------
Une todo el flujo:
  Acción -> Clasificación -> Árbol de decisión -> Actualizar amistad
         -> Elegir diálogo -> Guardar historial
"""

from collections import Counter

import almacenamiento
import evaluador
import motor as motores
import personalidad


class Asistente:
    def __init__(self):
        self.amistad, self.historial = almacenamiento.cargar(personalidad.AMISTAD_INICIAL)
        self.mensaje = personalidad.SALUDOS[self.nivel]
        self.ultima_reaccion = None
        self.motor = "reglas"

    @property
    def nivel(self):
        return personalidad.obtener_nivel(self.amistad)

    def cambiar_motor(self):
        """Alterna entre el motor de reglas y el arbol entrenado. Devuelve el nuevo motor."""
        self.motor = motores.siguiente(self.motor)
        return self.motor

    def procesar(self, accion):
        """Recibe una acción del jugador y devuelve lo que dice ECO."""
        tipo, _ = evaluador.clasificar(accion)
        reaccion, puntos = motores.decidir(self.motor, accion, self.nivel, self.historial)

        self.amistad = personalidad.limitar(self.amistad + puntos)
        self.mensaje = personalidad.elegir_dialogo(reaccion)
        self.ultima_reaccion = reaccion

        self.historial.append(
            almacenamiento.crear_entrada(accion, tipo, reaccion, puntos, self.amistad))
        almacenamiento.guardar(self.amistad, self.historial)
        return self.mensaje

    def ajustar(self, puntos, motivo, reaccion):
        """Cambio de amistad que viene del chat (insulto o perdón)."""
        self.amistad = personalidad.limitar(self.amistad + puntos)
        self.historial.append(
            almacenamiento.crear_entrada(motivo, "chat", reaccion, puntos, self.amistad))
        almacenamiento.guardar(self.amistad, self.historial)

    def saludo(self):
        """Frase de ECO según cómo está la relación ahora."""
        return personalidad.SALUDOS[self.nivel]

    def estadisticas(self):
        """Conteo total de acciones por tipo."""
        return Counter(e["tipo"] for e in self.historial)

    def reiniciar(self):
        self.amistad = personalidad.AMISTAD_INICIAL
        self.historial = []
        self.ultima_reaccion = None
        self.mensaje = personalidad.SALUDOS[self.nivel]
        almacenamiento.guardar(self.amistad, self.historial)
