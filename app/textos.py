import unicodedata

TILDE = "\u0303"
ULTIMO_CARACTER = "\U0010ffff"


def normalizar(texto):
    letras = []
    for caracter in unicodedata.normalize("NFD", texto):
        if caracter == TILDE and letras and letras[-1] in "nN":
            letras[-1] = "ñ"
        elif not unicodedata.combining(caracter):
            letras.append(caracter)
    return "".join(letras).casefold()


def clave_alfabetica(texto):
    return normalizar(texto).replace("ñ", "n" + ULTIMO_CARACTER)
