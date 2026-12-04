# ECO – Asistente de comportamiento adaptativo (prototipo)

Prototipo en Python de la IA compañera para el mod de Minecraft: **ECO observa lo que haces y te trata mejor o peor según tus acciones y tus muertes**.

## Cómo ejecutarlo

```
pip install pygame scikit-learn matplotlib pyttsx3
python main.py
```

- Haz clic en una acción (derecha) para simular lo que hace el jugador.
- Escribe en la caja de abajo y presiona **Enter** para platicar con ECO.
- **F5** reinicia la partida. El progreso se guarda solo en `progreso.json`.
- **M** cambia entre el motor de reglas y el árbol entrenado (ver abajo).
- **V** prende o apaga la voz de ECO.

## Módulos

| Archivo | Módulo | Qué hace |
|---|---|---|
| `evaluador.py` | Evaluador de acciones | Clasifica la acción y decide la reacción con el árbol de decisión escrito a mano |
| `arbol_entrenado.py` | Árbol entrenado (sklearn) | Un `DecisionTreeClassifier` que aprende la misma decisión a partir de ejemplos |
| `motor.py` | Selector de motor | Elige entre los dos motores anteriores; ambos devuelven lo mismo |
| `personalidad.py` | Sistema de personalidad | Amistad 0–100, 4 niveles de relación, diálogos |
| `conversacion.py` | Conversación | Entiende lo que le escribes y responde según tu historial |
| `asistente.py` | Asistente ECO | Une el flujo completo |
| `almacenamiento.py` | Almacenamiento | Guarda amistad e historial en JSON con fecha/hora |
| `voz.py` | Voz | Dice en voz alta lo que dice ECO (pyttsx3) |
| `main.py` | Interfaz | Ventana en Pygame |

## Flujo

Acción → Clasificación → Árbol de decisión → Actualizar amistad → Elegir diálogo → Guardar historial

## Algoritmos

**1. Puntuación (score).** Cada acción suma o resta amistad, y `limitar()` la mantiene entre 0 y 100.

| Acción | Tipo | Puntos |
|---|---|---|
| Proteger a un aldeano | positiva | +20 |
| Ayudar a un aldeano | positiva | +10 |
| Domesticar un lobo | positiva | +5 |
| Minar piedra / Explorar | neutral | 0 |
| Destruir una casa | negativa | −10 |
| Atacar a un aldeano | negativa | −20 |
| Morir | muerte | −5 |

**2. Niveles de relación.** 75–100 amistoso · 50–74 neutral · 25–49 distante · 0–24 hostil. El color y la cara de ECO cambian con el nivel.

**3. Árbol de decisión.** La reacción depende de la acción **y del contexto** (nivel + frecuencia de las últimas 10 acciones, contada con `Counter`):

```
¿Tipo de acción?
├── Positiva
│   ├── 3+ acciones malas recientes → desconfianza (solo la mitad de puntos)
│   ├── relación hostil             → sorpresa
│   └── si no                       → aprobación
├── Negativa
│   ├── ya hizo 2+ malas recientes  → desprecio (−5 extra)
│   ├── relación amistosa           → decepción
│   └── si no                       → enojo
├── Muerte
│   ├── ya murió 2+ veces reciente  → burla (−5 extra)
│   └── si no                       → muerte
└── Neutral                         → neutral
```

Así, un jugador que se equivoca una vez no recibe el mismo trato que uno que hace daño todo el tiempo.

**4. Selección de diálogo.** Cada reacción tiene varias frases y `random.choice` elige una, para que ECO no repita siempre lo mismo.

## Dos motores de decisión (y como cambiar entre ellos)

ECO puede decidir sus reacciones de dos formas distintas, sin cambiar nada más del programa:

| Motor | Archivo | Como decide |
|---|---|---|
| **Reglas** (el de arriba) | `evaluador.py` | If/else escritos a mano por el equipo |
| **Entrenado** | `arbol_entrenado.py` | Un `DecisionTreeClassifier` de **scikit-learn** que aprendio la decision a partir de ejemplos |

Los ejemplos de entrenamiento se generan con todas las combinaciones posibles de (tipo de accion, nivel de relacion, acciones malas recientes, muertes recientes), etiquetadas usando el propio arbol de reglas. Por eso, al inicio, el arbol entrenado reproduce exactamente la misma politica — es el mismo arbol de decision, visto desde dos tecnologias distintas (reglas fijas vs. modelo aprendido).

Presiona **M** en la ventana de Pygame para alternar entre los dos; arriba a la izquierda se ve cual esta activo. El cambio lo maneja `motor.py`, que expone una sola funcion `decidir()` usada por `asistente.py` — ni el resto de la interfaz ni el puente con Minecraft necesitan saber cual de los dos esta decidiendo.

**Dentro de Minecraft** no hay tecla que presionar, asi que el cambio es por chat: escribe **`eco cambia de motor`** y ECO te confirma cual quedo activo (`puente.py` reconoce esa frase antes de mandarla a `conversacion.py`).

## Voz dentro de Minecraft

`puente.py` tambien hace que ECO diga sus reacciones y respuestas en voz alta (por las bocinas de la computadora donde corre el puente, no dentro del juego en si — Minecraft no tiene forma de reproducir audio por si solo). Escribe **`eco cambia de voz`** en el chat para prenderla o apagarla.

Para ver el arbol entrenado dibujado (util para la presentacion):

```
python arbol_entrenado.py
```

Esto imprime el arbol en texto y guarda `arbol_entrenado.png`.

## Voz

`voz.py` usa **pyttsx3** (el motor de voz de Windows, SAPI) para que ECO diga en voz alta cada reacción y cada respuesta del chat. Si hay una voz en español instalada en el sistema la usa automáticamente; si no, usa la que venga por defecto.

El motor de voz se crea **una sola vez** y se "alimenta" llamando a `voz.actualizar()` en cada vuelta del bucle principal (de `main.py` o de `puente.py`), en vez de bloquear la ventana esperando a que termine de hablar. Esto no es solo estilo: crear el motor de voz repetidas veces (aunque sea en hilos nuevos cada vez) se queda mudo después de un par de frases en Windows — es un bug conocido de pyttsx3 con SAPI5. Con un solo motor de verdad no hay motores repetidos que se puedan quedar mudos.

Tecla **V** la prende o apaga en cualquier momento (se ve el estado junto al del motor, arriba a la izquierda).

## Librerías

Pygame (interfaz), random (diálogos), json (guardar), datetime (fecha de cada acción), collections.Counter (frecuencia de acciones), scikit-learn (árbol de decisión entrenado), matplotlib (dibujar ese árbol), pyttsx3 (voz).

---

# Puente con Minecraft (`puente.py`)

ECO dentro del juego: lee el registro del servidor, reacciona con el mismo árbol de decisión y te habla por el chat.

```
Minecraft (servidor) ──escribe──> logs/latest.log ──lee──> puente.py ──> ECO (árbol de decisión, amistad)
        ^                                                                    │
        └──────────── /tellraw por RCON (mensaje en el chat) <───────────────┘
```

## Qué detecta

| En el juego | Línea del registro (en inglés) | Acción de ECO |
|---|---|---|
| Mueres | `Steve fell from a high place`, `Steve was slain by Zombie`... | Morir |
| Matas a un aldeano | `Villager ... died, message: 'Villager was slain by Steve'` | Atacar a un aldeano |
| Domesticas un animal | logro `[Best Friends Forever]` | Domesticar un lobo |
| Ganas una invasión | logro `[Hero of the Village]` | Proteger a un aldeano |
| Comercias con un aldeano | logro `[What a Deal!]` | Ayudar a un aldeano |
| Escribes "eco" en el chat | `<Steve> eco por qué me odias` | Platica contigo (ver Conversación) |

Los logros solo cuentan la primera vez que los consigues en ese mundo. Las muertes y los aldeanos cuentan siempre.

## Cómo montarlo (Minecraft Java Edition)

1. Necesitas **Java 25** (las versiones nuevas de Minecraft ya no arrancan con Java 21 ni con Java 8) y el **server.jar** oficial (minecraft.net → Descargar servidor). Ponlo en una carpeta, por ejemplo `C:\servidor_minecraft`.
2. Ejecútalo una vez: `java -jar server.jar nogui`. Se cierra solo; abre `eula.txt` y cambia `eula=false` por `eula=true`.
3. En `server.properties` cambia:
   ```
   enable-rcon=true
   rcon.password=eco123
   rcon.port=25575
   online-mode=false
   ```
   (`online-mode=false` solo si no tienes cuenta original; con cuenta original déjalo en `true`.)
4. Enciende el servidor otra vez: `java -jar server.jar nogui`.
5. Instala la librería: `pip install mcrcon`.
6. Abre `puente.py` y ajusta arriba: `CARPETA_SERVIDOR`, `JUGADOR` (tu nombre exacto en Minecraft) y `RCON_CLAVE`.
7. Ejecuta `python puente.py`.
8. Entra a Minecraft → Multijugador → Agregar servidor → dirección `localhost`.

Para probarlo sin RCON usa `python puente.py --consola`: lee el juego igual, pero ECO contesta en la terminal.

## Algoritmo extra del puente

**Reconocimiento de eventos con expresiones regulares.** Cada línea nueva del registro se compara contra patrones (`re`): aldeano muerto, logro, chat y muerte. Si coincide y el nombre es el del jugador, se convierte en una acción y entra al mismo árbol de decisión del prototipo. El script lee el archivo como `tail -f`: empieza al final (no repite lo viejo) y, si el servidor se reinicia, vuelve a abrir el registro.

---

# Conversación (`conversacion.py`)

Funciona en la ventana de prueba (caja de abajo) y en Minecraft (cualquier mensaje con "eco").

**Algoritmo: clasificación de intenciones por palabras clave.**
1. Normaliza el texto: minúsculas, sin acentos ni signos ("¿Por qué me ODIAS?" → "por que me odias").
2. Compara contra frases clave de cada intención. Cada coincidencia suma tantos puntos como palabras tenga la frase, así que "por que me odias" (4) gana sobre "odio" (1).
3. Responde según la intención, el nivel de relación y tu historial real.

| Pregúntale (con "eco") | ECO responde |
|---|---|
| hola / cómo estás / quién eres / de dónde vienes | Saludo, cómo se siente y su origen, según la relación |
| cómo vamos | Tu amistad y nivel |
| por qué me odias | La lista de lo malo que has hecho |
| qué hice bien | La lista de lo bueno |
| cuántas veces he muerto / cuántos aldeanos / mi lobo | Tus números reales del historial |
| dónde hay diamantes / hierro / netherite | Tip real del juego |
| cómo voy al nether / creepers / endermans / dragón / noche / comida / esmeraldas | Tip real del juego |
| dame un consejo / estoy aburrido | Qué hacer según tu situación |
| estoy triste | Te anima, aunque te odie |
| cuéntame un chiste / dime un secreto / tu favorito / qué hora es | Respuestas con personalidad |
| perdón | +3 de amistad, solo una vez por cada mala acción |
| un insulto | −3 de amistad |
| te quiero / gracias / adiós | Responde según qué tan bien te lleves con él |
| qué puedes hacer | Lista de temas |

**Memoria de la conversación:**
- Recuerda el tema anterior: después de "cómo vamos" puedes decir "¿por qué?" y te explica; después de un chiste, "otro"; después de un tip, "más".
- Si le preguntas lo mismo 3 veces seguidas, se fastidia y te lo dice.
