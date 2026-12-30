"""Comparación y orden alfabético de textos (RN-19 y RN-23).

Es la única definición de cuándo dos textos se consideran iguales: la usan los
filtros del listado y el resumen por persona.
"""

import unicodedata

TILDE: str = "\u0303"
ULTIMO_CARACTER: str = "\U0010ffff"


def normalizar(texto: str) -> str:
    """Prepara un texto para compararlo sin mayúsculas ni marcas.

    La ñ se conserva como una letra distinta de la n, tanto si llega como un
    solo carácter como si llega como una n seguida de la tilde combinable. Los
    espacios no cambian.

    Args:
        texto: Texto original.

    Returns:
        El texto en minúsculas, sin acentos, diéresis ni otras marcas.
    """
    letras: list[str] = []
    for caracter in unicodedata.normalize("NFD", texto):
        if caracter == TILDE and letras and letras[-1] in "nN":
            letras[-1] = "ñ"
        elif not unicodedata.combining(caracter):
            letras.append(caracter)
    return "".join(letras).casefold()


def clave_alfabetica(texto: str) -> str:
    """Calcula la clave para ordenar textos con la ñ entre la n y la o.

    Args:
        texto: Texto original.

    Returns:
        El texto normalizado, con cada ñ cambiada por una n seguida del último
        carácter Unicode, para que vaya detrás de cualquier otra n.
    """
    return normalizar(texto).replace("ñ", "n" + ULTIMO_CARACTER)
