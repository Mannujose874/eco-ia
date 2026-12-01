"""
MODULO: Arbol de decision entrenado (sklearn)
----------------------------------------------
Segundo motor de decision para ECO. En vez de las reglas escritas a
mano de evaluador.py, aqui un DecisionTreeClassifier APRENDE a elegir
la reaccion a partir de ejemplos (tipo de accion, nivel de relacion,
y cuantas acciones malas/muertes hay entre las recientes).

Los ejemplos de entrenamiento se generan a partir del mismo arbol de
reglas de evaluador.arbol_de_decision(), asi que al principio el
arbol entrenado reproduce la misma politica que el de reglas. Es el
punto de partida para, mas adelante, entrenarlo con datos reales de
partidas si se quiere que aprenda algo distinto.
"""

from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

import evaluador

TIPOS = ("positiva", "negativa", "neutral", "muerte")
NIVELES = ("amistoso", "neutral", "distante", "hostil")
MAX_RECIENTES = evaluador.MEMORIA_RECIENTE

CARACTERISTICAS = ["tipo", "nivel", "malas_recientes", "muertes_recientes"]


def _codificar(tipo, nivel, malas, muertes):
    """El arbol de sklearn solo entiende numeros: tipo y nivel se pasan a su indice."""
    return [TIPOS.index(tipo), NIVELES.index(nivel), malas, muertes]


def _generar_dataset():
    """Un ejemplo por cada combinacion de caracteristicas, etiquetado con el motor de reglas."""
    X, y = [], []
    for tipo in TIPOS:
        for nivel in NIVELES:
            for malas in range(MAX_RECIENTES + 1):
                for muertes in range(MAX_RECIENTES + 1):
                    etiqueta = evaluador.arbol_de_decision(tipo, nivel, malas, muertes)
                    X.append(_codificar(tipo, nivel, malas, muertes))
                    y.append(etiqueta)
    return X, y


def _entrenar():
    X, y = _generar_dataset()
    arbol = DecisionTreeClassifier(max_depth=6, random_state=0)
    arbol.fit(X, y)
    return arbol


ARBOL = _entrenar()  # se entrena una sola vez, al importar el modulo


def decidir_entrenado(nombre_accion, nivel, historial):
    """Misma firma que evaluador.decidir_reaccion, pero decide con el arbol entrenado."""
    tipo, puntos_base = evaluador.clasificar(nombre_accion)
    recientes = evaluador.contar_recientes(historial)
    malas = recientes["negativa"]
    muertes = recientes["muerte"]

    entrada = [_codificar(tipo, nivel, malas, muertes)]
    reaccion = ARBOL.predict(entrada)[0]
    puntos = evaluador.aplicar_modificador(reaccion, puntos_base)
    return reaccion, puntos


def exportar_imagen(ruta="arbol_entrenado.png"):
    """Dibuja el arbol entrenado en una imagen, para mostrarlo en la presentacion."""
    import matplotlib.pyplot as plt

    plt.figure(figsize=(22, 10))
    plot_tree(ARBOL, feature_names=CARACTERISTICAS, class_names=list(ARBOL.classes_),
              filled=True, rounded=True, fontsize=7)
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)
    plt.close()
    return ruta


def exportar_texto():
    """Version en texto del arbol (no necesita matplotlib)."""
    return export_text(ARBOL, feature_names=CARACTERISTICAS)


if __name__ == "__main__":
    print(exportar_texto())
    ruta = exportar_imagen()
    print(f"\nImagen guardada en: {ruta}")
