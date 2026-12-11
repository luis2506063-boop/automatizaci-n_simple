import re
import unicodedata


def sanitizar(name):
    """
    Extrae el nombre de una empresa o ticker de una consulta en lenguaje natural.

    Argumentos:
        name (str): Cadena de texto a sanitizar.

    Retorna:
        str: El nombre del sujeto extraído y limpio.
    """
    name = unicodedata.normalize("NFKD", name.lower())
    name = "".join(char for char in name if not unicodedata.combining(char))
    name = re.sub(r"[^\w.\- ]", " ", name)
    name = re.sub(r"\s+", " ", name).strip()

    keyword = re.search(
        r"\b(?:precio|cotizacion|valor|stock|ticker|accion(?:es)?|cuesta|cotiza|price|quote)\b",
        name,
    )
    if keyword:
        name = name[keyword.end():].strip()

    leading_words = (
        r"^(?:(?:de|del|la|el|las|los|una|un|actual|hoy|accion(?:es)?|"
        r"share|shares|the|of)\s+)+"
    )
    return re.sub(leading_words, "", name).strip()
