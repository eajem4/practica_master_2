import unicodedata

TILDE = "\u0303"


def normalizar(texto):
    letras = []
    for caracter in unicodedata.normalize("NFD", texto):
        if caracter == TILDE and letras and letras[-1] in "nN":
            letras[-1] = "ñ"
        elif not unicodedata.combining(caracter):
            letras.append(caracter)
    return "".join(letras).casefold()
