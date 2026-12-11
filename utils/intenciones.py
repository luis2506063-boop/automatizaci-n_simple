import re
import unicodedata


def detectar_intencion(user_input):
    """Devuelve 'clima', 'acciones' o None según las palabras de la consulta."""
    normalized = unicodedata.normalize("NFKD", user_input.lower())
    normalized = "".join(
        char for char in normalized if not unicodedata.combining(char)
    )

    if re.search(r"\b(?:clima|temperatura|tiempo|grados?)\b", normalized):
        return "clima"
    if re.search(
        r"\b(?:precio|accion(?:es)?|valor|cotizacion|stock|ticker|cuesta|cotiza)\b",
        normalized,
    ):
        return "acciones"
    return None
