"""
MÓDULO: Conversación
--------------------
Permite platicar con ECO. Funciona en 3 pasos:

1) NORMALIZAR el texto: minúsculas, sin acentos ni signos ("¿Por qué me ODIAS?" -> "por que me odias").
2) CLASIFICAR LA INTENCIÓN por palabras clave: cada intención tiene frases;
   gana la que sume más palabras coincidentes (las frases largas pesan más,
   así "por que me odias" gana sobre "odio").
3) RESPONDER según la intención, el nivel de relación y el historial
   (cuántas veces moriste, cuántos aldeanos atacaste, etc.).

Memoria de la conversación:
  - Recuerda el último tema, así entiende preguntas de seguimiento ("¿por qué?", "otro", "más").
  - Si repites lo mismo 3 veces seguidas, se fastidia.

Solo dos cosas del chat cambian la amistad: insultarlo (-3) y pedir perdón
después de una mala acción (+3, una vez por cada mala acción).
"""

import random
import re
import unicodedata
from collections import Counter
from datetime import datetime

# ------------------------------------------------------------------
# 1) INTENCIONES: frases clave de cada tema
# ------------------------------------------------------------------
INTENCIONES = {
    "saludo":       ["hola", "buenas", "que onda", "hey", "buenos dias", "buenas tardes",
                     "buenas noches", "saludos", "que tal", "ola"],
    "estado":       ["como vamos", "como estamos", "amistad", "que piensas de mi", "como me ves",
                     "relacion", "me quieres", "que opinas de mi", "como estas conmigo",
                     "somos amigos", "me odias todavia"],
    "sentimiento":  ["como estas", "como te sientes", "estas bien", "estas feliz", "estas triste",
                     "que sientes", "tienes sentimientos"],
    "odio":         ["por que me odias", "me odias", "odias", "por que estas enojado", "enojado",
                     "me desprecias", "por que me tratas asi", "por que eres asi", "por que eres tan malo"],
    "logros":       ["que hice bien", "que he hecho bien", "mis logros", "buenas acciones",
                     "algo bueno", "hice algo bien"],
    "muertes":      ["cuantas veces he muerto", "muerto", "muertes", "morido", "mori", "muero"],
    "aldeanos":     ["aldeano", "aldeanos", "cuantos aldeanos", "casas", "destrui", "aldea"],
    "mascota":      ["lobo", "lobos", "perro", "perrito", "mascota", "gato"],
    "perdon":       ["perdon", "lo siento", "disculpa", "perdoname", "no volvera a pasar", "me arrepiento"],
    "gracias":      ["gracias", "te agradezco", "muchas gracias"],
    "quien":        ["quien eres", "que eres", "como te llamas", "tu nombre"],
    "origen":       ["de donde vienes", "de donde eres", "eres real", "eres una ia",
                     "eres inteligente", "quien te creo", "quien te hizo", "eres humano", "estas vivo"],
    "consejo":      ["consejo", "ayudame", "como mejoro", "como te caigo bien", "como subo",
                     "que me recomiendas", "como gano tu confianza"],
    "aburrido":     ["aburrido", "aburrida", "que hago ahora", "que hago", "no se que hacer"],
    "triste":       ["estoy triste", "me siento mal", "tuve un mal dia", "estoy cansado", "me fue mal"],
    "chiste":       ["chiste", "cuentame un chiste", "algo gracioso", "hazme reir", "broma"],
    "secreto":      ["secreto", "dime un secreto", "cuentame algo", "algo que no sepa"],
    "favorito":     ["favorito", "favorita", "que te gusta", "te gusta"],
    "hora":         ["que hora es", "hora", "que dia es", "fecha"],
    "insulto":      ["tonto", "inutil", "callate", "te odio", "feo", "basura", "estupido",
                     "eres malo", "no sirves", "menso"],
    "carino":       ["te quiero", "eres genial", "eres el mejor", "me caes bien", "eres mi amigo",
                     "amigos", "eres lindo", "te extrane"],
    "despedida":    ["adios", "bye", "nos vemos", "me voy", "hasta luego", "chao"],
    "ayuda":        ["que puedes hacer", "que sabes hacer", "opciones", "de que hablamos",
                     "de que podemos hablar", "temas"],
    "seguimiento":  ["por que", "y eso", "explicate", "en serio", "neta", "otro", "otra", "mas", "dime mas"],
}

# Tips reales de Minecraft: cada uno es su propia intención ("tip_diamantes", ...)
TIPS = {
    "diamantes": (["diamante", "diamantes", "donde hay diamantes"],
                  "Los diamantes abundan cerca de la capa Y -59, en la pizarra profunda. Necesitas pico de hierro o mejor."),
    "hierro":    (["hierro", "donde hay hierro"],
                  "El hierro sale mucho alrededor de la capa Y 16 y en montañas altas. Los gólems de hierro también lo sueltan."),
    "netherite": (["netherite", "escombros antiguos", "escombro"],
                  "Busca escombros antiguos en el Nether cerca de la capa Y 15. Ahí las camas explotan: úsalas como explosivo."),
    "portal":    (["portal", "nether", "ir al nether"],
                  "Haz un marco de obsidiana de 4x5 y enciéndelo con pedernal y acero. Lleva bloques y algo de comida."),
    "creeper":   (["creeper", "creepers"],
                  "Los creepers les tienen miedo a los gatos y ocelotes. Si escuchas el siseo, retrocede, no le pegues de frente."),
    "enderman":  (["enderman", "endermans", "endermen"],
                  "No mires a los endermans a los ojos. Si te persiguen, métete bajo un techo de dos bloques o al agua."),
    "dragon":    (["dragon", "end", "matar al dragon", "ender dragon"],
                  "Para el dragón: primero rompe los cristales de las torres, lleva arco, cubetas de agua y muchos bloques."),
    "noche":     (["noche", "dormir", "cama", "zombis"],
                  "Duerme en una cama para saltarte la noche y fijar tu punto de reaparición. Así mueres menos. En teoría."),
    "comida":    (["comida", "hambre", "comer"],
                  "Cocina la carne en un horno o fogata; llena mucho más que cruda. El filete cocido es de lo mejor."),
    "esmeraldas": (["esmeralda", "esmeraldas", "comerciar", "tradear"],
                   "Los aldeanos comercian con esmeraldas. Dale un bloque de trabajo a un aldeano sin oficio y tendrá profesión."),
}
for tema, (claves, _) in TIPS.items():
    INTENCIONES["tip_" + tema] = claves

# ------------------------------------------------------------------
# 2) RESPUESTAS: "buena" = amistoso/neutral, "mala" = distante/hostil
# ------------------------------------------------------------------
RESPUESTAS = {
    "saludo": {
        "buena": ["Hola. Me da gusto verte, más o menos.", "Hey. Sigo aquí, observando.",
                  "Hola, aventurero. ¿Qué vamos a hacer hoy?", "¡Volviste! Y sigues vivo. Bien."],
        "mala":  ["Ah. Eres tú.", "Hola. No te emociones, sigo sin confiar en ti.",
                  "¿Qué quieres?", "Mira quién apareció. El terror de las aldeas."],
    },
    "estado": {
        "buena": ["Vamos bien: {amistad}/100. No lo arruines.",
                  "Te tengo en {amistad}/100. Eso es casi un cumplido.",
                  "Relación {nivel}. Me sorprendes para bien."],
        "mala":  ["{amistad}/100. Y te estoy haciendo un favor.",
                  "¿Nuestra relación? {nivel}. Tú sabes por qué.",
                  "{amistad}/100. Si fuera calificación, reprobarías."],
    },
    "sentimiento": {
        "buena": ["Estoy bien. Que no hayas lastimado aldeanos hoy ayuda.",
                  "Tranquilo. Es agradable acompañar a alguien decente.",
                  "Bien, gracias por preguntar. Casi nadie lo hace."],
        "mala":  ["¿Cómo crees que estoy, acompañando a alguien como tú?",
                  "Cansado. Ver tus decisiones agota a cualquiera.",
                  "Estaría mejor con otro jugador."],
    },
    "gracias": {
        "buena": ["De nada. Para eso estoy.", "No hay de qué. Sigue así.", "Cuando quieras."],
        "mala":  ["No me agradezcas. Mejórate.", "Guárdate las gracias, prefiero hechos.", "Ajá."],
    },
    "quien": {
        "buena": ["Soy ECO. Te acompaño y te juzgo. Hoy, sobre todo, te acompaño.",
                  "ECO. Tu conciencia, pero con mejor memoria.",
                  "Soy ECO, tu compañero. Recuerdo todo lo que haces, lo bueno también."],
        "mala":  ["Soy ECO. La voz que recuerda todo lo malo que haces.",
                  "ECO. Y no, no soy tu amigo.",
                  "Alguien que te ve. Siempre."],
    },
    "origen": {
        "buena": ["Soy una IA hecha en Python. Leo lo que pasa en el mundo y decido qué pensar de ti.",
                  "Nací en un archivo .py. Desde entonces solo te observo a ti. Qué suerte la mía.",
                  "¿Real? Tan real como tus {muertes} muertes."],
        "mala":  ["Soy una IA. Y aun así tengo mejor criterio que tú.",
                  "Me programaron para juzgarte. Contigo nunca me falta trabajo.",
                  "Vengo de un archivo de Python. Tú vienes de la lava, por lo visto."],
    },
    "carino": {
        "buena": ["...Tú también me caes bien. No se lo digas a nadie.",
                  "Lo sé. Pero gracias por decirlo.", "Eso... no lo esperaba. Gracias."],
        "mala":  ["Palabras bonitas de alguien con {malas} malas acciones.",
                  "Qué tierno. No funciona.", "Los aldeanos también te querían. Mira cómo acabó."],
    },
    "despedida": {
        "buena": ["Nos vemos. Intenta no morir.", "Adiós. Aquí estaré.", "Cuídate. Y cuida la aldea."],
        "mala":  ["Por fin.", "Vete. Los aldeanos respiran tranquilos.", "No te extrañaré."],
    },
    "aburrido": {
        "buena": ["Construye una granja, explora una cueva o ve por diamantes. Pregúntame cómo.",
                  "¿Aburrido? Ve al Nether. Ahí nadie se aburre. Ni sobrevive mucho.",
                  "Domestica un lobo. Te hace compañía y no te juzga como yo."],
        "mala":  ["Podrías hacer algo bueno, para variar.",
                  "Ve a ayudar a una aldea. Les debes varias.",
                  "Aburrido estoy yo de verte."],
    },
    "triste": {
        "buena": ["Oye... los días malos pasan. Aquí sigo, si quieres platicar.",
                  "Lo siento. Descansa un rato; el mundo sigue aquí cuando vuelvas.",
                  "Ánimo. Hasta los creepers tienen días malos."],
        "mala":  ["...Bueno. Aunque no me caigas bien, no me gusta verte así. Descansa.",
                  "Hoy no te voy a regañar. Solo por hoy.",
                  "Mira, mañana es otro día. Y otra oportunidad de no matar aldeanos."],
    },
    "chiste": {
        "buena": ["¿Por qué el creeper no tiene amigos? Porque cada abrazo termina en explosión.",
                  "¿Por qué Steve no usa reloj? Porque se salta todas las noches durmiendo.",
                  "Un zombi entra a una aldea. Todos gritan. Él también: amaneció.",
                  "¿Qué le dijo el esqueleto al jugador? Nada, solo le tiró una indirecta. Con flecha."],
        "mala":  ["¿Un chiste? Tu historial: {muertes} muertes y {malas} malas acciones.",
                  "El chiste eres tú. Pero va: ¿por qué el creeper no tiene amigos? Porque se parece a ti.",
                  "No estoy de humor. Bueno, uno: un jugador pidió un chiste después de atacar aldeanos. Fin."],
    },
    "secreto": {
        "buena": ["Secreto: cuando ayudas a un aldeano, subo tu amistad antes de que termines de hacerlo.",
                  "Te confieso algo: me caes mejor de lo que digo.",
                  "Secreto: recuerdo tus últimas 10 acciones. Las malas pesan más."],
        "mala":  ["Secreto: si haces muchas cosas malas seguidas, solo te doy la mitad de puntos por las buenas.",
                  "El único secreto aquí es por qué sigo contigo.",
                  "Secreto: pedir perdón sí sirve. Una vez. No abuses."],
    },
    "favorito": {
        "buena": ["Mi bloque favorito: la cama. Evita que mueras.",
                  "Me gustan los lobos. Leales, como deberías ser tú.",
                  "Mi momento favorito es cuando no haces nada destructivo."],
        "mala":  ["Mi cosa favorita es cuando te desconectas.",
                  "Me gustan los aldeanos. Vivos, de preferencia.",
                  "Favorito: el silencio."],
    },
    "ayuda": {
        "buena": ["Pregúntame cómo vamos, qué hiciste bien, por qué te odio, tus muertes, "
                  "dónde hay diamantes o hierro, cómo ir al Nether, un chiste o un secreto."],
        "mala":  ["Puedes preguntarme cómo vamos, por qué te odio, tus muertes, tus aldeanos, "
                  "tips del juego o pedirme un chiste. O pedir perdón, que buena falta te hace."],
    },
    "desconocido": {
        "buena": ["No entendí eso. Escribe 'eco qué puedes hacer' para ver de qué hablamos.",
                  "Hmm. ¿Me lo dices de otra forma?", "Eso no lo sé. Pregúntame del juego o de ti."],
        "mala":  ["No sé qué dijiste y, sinceramente, no me importa.",
                  "Habla claro o no hables.", "¿Eso era una pregunta?"],
    },
}


def normalizar(texto):
    """Minúsculas, sin acentos, sin signos y sin la palabra 'eco'."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^a-zñ0-9 ]", " ", texto)
    palabras = [p for p in texto.split() if p != "eco"]
    return " ".join(palabras)


def clasificar_intencion(texto):
    """Devuelve la intención con más puntos (puntos = palabras de las frases que coinciden)."""
    texto = " " + normalizar(texto) + " "
    mejor, mejor_puntos = "desconocido", 0
    for intencion, frases in INTENCIONES.items():
        puntos = sum(len(f.split()) for f in frases if " " + f + " " in texto)
        if puntos > mejor_puntos:
            mejor, mejor_puntos = intencion, puntos
    return mejor


def plural(n, singular, plural_):
    return f"{n} {singular if n == 1 else plural_}"


# ------------------------------------------------------------------
# 3) CONVERSACIÓN
# ------------------------------------------------------------------
class Conversacion:
    def __init__(self, asistente):
        self.eco = asistente
        self.ultimas_intenciones = []
        self.tema_anterior = None

    def datos(self):
        """Lo que ECO sabe de ti, para meterlo en sus respuestas."""
        acciones = Counter(e["accion"] for e in self.eco.historial)
        tipos = self.eco.estadisticas()
        return {
            "amistad": self.eco.amistad,
            "nivel": self.eco.nivel,
            "muertes": acciones["Morir"],
            "aldeanos": acciones["Atacar a un aldeano"],
            "casas": acciones["Destruir una casa"],
            "ayudas": acciones["Ayudar a un aldeano"],
            "protegidos": acciones["Proteger a un aldeano"],
            "lobos": acciones["Domesticar un lobo"],
            "malas": tipos["negativa"],
            "buenas": tipos["positiva"],
        }

    def responder(self, texto):
        intencion = clasificar_intencion(texto)

        # Pregunta de seguimiento: "¿por qué?", "otro", "más" -> se refiere al tema anterior
        if intencion == "seguimiento":
            intencion = self._seguimiento()

        d = self.datos()
        grupo = "buena" if d["nivel"] in ("amistoso", "neutral") else "mala"

        # Si repites lo mismo 3 veces seguidas, se fastidia (chistes y tips sí se pueden repetir)
        self.ultimas_intenciones = (self.ultimas_intenciones + [intencion])[-3:]
        repetido = (len(self.ultimas_intenciones) == 3 and len(set(self.ultimas_intenciones)) == 1
                    and intencion not in ("desconocido", "chiste", "secreto") and not intencion.startswith("tip_"))

        if repetido:
            respuesta = random.choice([
                "Ya me preguntaste eso. Mi respuesta no va a cambiar porque insistas.",
                "¿Otra vez? Te escuché las primeras dos veces.",
            ])
        elif intencion.startswith("tip_"):
            respuesta = self._tip(intencion[4:], grupo)
        elif hasattr(self, "_" + intencion):
            respuesta = getattr(self, "_" + intencion)(d)
        else:
            respuesta = random.choice(RESPUESTAS[intencion][grupo]).format(**d)

        self.tema_anterior = intencion
        self.eco.mensaje = respuesta
        self.eco.ultima_reaccion = f"charla: {intencion}"
        return respuesta

    # ---------- memoria de la conversación ----------

    def _seguimiento(self):
        anterior = self.tema_anterior
        if anterior in ("estado", "sentimiento", "insulto"):
            return "odio"          # "¿por qué?" -> te explica sus razones
        if anterior in ("chiste", "secreto", "aburrido"):
            return anterior        # "otro" -> otro chiste / secreto / idea
        if anterior and anterior.startswith("tip_"):
            otros = [t for t in TIPS if "tip_" + t != anterior]
            return "tip_" + random.choice(otros)   # "más" -> otro tip
        return "desconocido"

    # ---------- respuestas que dependen de tu historial ----------

    def _tip(self, tema, grupo):
        dato = TIPS[tema][1]
        if grupo == "buena":
            inicio = random.choice(["Te ayudo. ", "Buena pregunta. ", "Anota esto. "])
        else:
            inicio = random.choice(["Te lo digo solo para que dejes de morir. ",
                                    "No lo mereces, pero bueno. ", "Escucha bien, no lo repito. "])
        return inicio + dato

    def _odio(self, d):
        if d["malas"] == 0 and d["muertes"] < 3:
            return random.choice(["¿Odiarte? Todavía no me das motivos. Todavía.",
                                  "No te odio. Pero te estoy vigilando."])
        partes = []
        if d["aldeanos"]:
            partes.append("atacaste " + plural(d["aldeanos"], "aldeano", "aldeanos"))
        if d["casas"]:
            partes.append("destruiste " + plural(d["casas"], "casa", "casas"))
        if d["muertes"]:
            partes.append("moriste " + plural(d["muertes"], "vez", "veces"))
        return "¿Quieres la lista? " + ", ".join(partes) + ". ¿Necesitas más razones?"

    def _logros(self, d):
        if d["buenas"] == 0:
            return random.choice(["¿Algo bueno? Estoy buscando... no, nada.",
                                  "Todavía no has hecho nada bueno. Ahí está la aldea, por si quieres empezar."])
        partes = []
        if d["ayudas"]:
            partes.append("ayudaste a " + plural(d["ayudas"], "aldeano", "aldeanos"))
        if d["protegidos"]:
            partes.append("defendiste la aldea " + plural(d["protegidos"], "vez", "veces"))
        if d["lobos"]:
            partes.append("domesticaste " + plural(d["lobos"], "lobo", "lobos"))
        texto = "Lo bueno: " + ", ".join(partes) + "."
        if d["malas"] > d["buenas"]:
            texto += " Lástima que lo malo pese más."
        return texto

    def _muertes(self, d):
        m = d["muertes"]
        if m == 0:
            return "Cero muertes. Impresionante. No te acostumbres."
        if m < 3:
            return f"Has muerto {plural(m, 'vez', 'veces')}. Todavía es perdonable."
        return random.choice([
            f"{m} muertes. A este paso los zombis te van a nombrar empleado del mes.",
            f"{m} veces. Ya conozco tu punto de reaparición mejor que mi propio código.",
        ])

    def _aldeanos(self, d):
        if d["aldeanos"] == 0 and d["casas"] == 0:
            return "No has lastimado a ningún aldeano. Sigue así y quizá hablemos bien."
        return (f"Atacaste {plural(d['aldeanos'], 'aldeano', 'aldeanos')} y destruiste "
                f"{plural(d['casas'], 'casa', 'casas')}. Ellos no lo olvidan. Yo tampoco.")

    def _mascota(self, d):
        if d["lobos"] == 0:
            return "No tienes mascota. Domestica un lobo con huesos; te defenderá. Y me caerás mejor."
        cuida = "Cuídalo" if d["lobos"] == 1 else "Cuídalos"
        return f"Has domesticado {plural(d['lobos'], 'lobo', 'lobos')}. {cuida}. Es de lo poco que haces bien."

    def _perdon(self, d):
        # Busca hacia atrás: ¿hubo una mala acción desde el último perdón aceptado?
        for e in reversed(self.eco.historial):
            if e["reaccion"] == "perdon":
                return "Ya te disculpaste. Ahora demuéstralo con hechos."
            if e["tipo"] == "negativa":
                self.eco.ajustar(3, "Pedir perdón", "perdon")
                if d["nivel"] == "hostil":
                    return "...Lo anoto. Pero un perdón no revive aldeanos. +3."
                return "Está bien. Acepto tu disculpa. Que no se repita. +3."
        return "¿Perdón por qué? No has hecho nada malo... todavía."

    def _insulto(self, d):
        self.eco.ajustar(-3, "Insultar a ECO", "insulto")
        return random.choice(["Qué original. -3 de amistad, por si te interesa.",
                              "Lo anoto junto con todo lo demás. -3.",
                              "Sigue así y llegamos a cero más rápido. -3."])

    def _consejo(self, d):
        if d["muertes"] >= 3:
            return "Consejo: deja de morir. Duerme en una cama y no cargues todo encima."
        if d["malas"] > d["buenas"]:
            return "Si quieres que te trate mejor: protege aldeanos, comercia con ellos o defiende una aldea."
        if d["amistad"] >= 75:
            return "No necesitas consejos. Solo no lo arruines."
        return "Domestica un lobo, ayuda a la aldea y mantente vivo. Lo básico."

    def _hora(self, d):
        ahora = datetime.now().strftime("%H:%M")
        if d["nivel"] in ("amistoso", "neutral"):
            return f"Son las {ahora} en tu mundo real. ¿No deberías descansar?"
        return f"Son las {ahora}. Hora de que hagas algo bueno, para variar."
