# Módulo encargado de la integración con servicios meteorológicos externos
import re
from urllib.parse import quote

import requests


def extraer_ciudad(user_input):
    """Extrae una ciudad de consultas como 'temperatura actual en Madrid'."""
    text = user_input.strip()
    keyword = re.search(
        r"\b(?:clima|temperatura|tiempo|grados?)\b",
        text,
        re.IGNORECASE,
    )
    if keyword:
        text = text[keyword.end():]
        text = re.sub(
            r"^(?:(?:\s+|,)*(?:actualmente|actual|hoy|de hoy|para hoy|"
            r"est[aá]|hay|hace|tiene|queda|se encuentra|se siente|"
            r"en|de|del|la|el|un|una)\s+)+",
            "",
            text,
            flags=re.IGNORECASE,
        )

    text = re.sub(r"^[¿¡\s]+|[\s?!.¡¿]+$", "", text)
    return re.sub(r"\s+", " ", text).strip()


def obtener_clima(driver, user_input):
    """
    Obtiene la temperatura actual de una ciudad utilizando el servicio wttr.in.
    
    Argumentos:
        driver: Instancia de Selenium WebDriver (no se usa en esta implementación, pero se mantiene por compatibilidad).
        user_input: El texto ingresado por el usuario o ya procesado.
    
    Retorna:
        Una cadena con la temperatura o un mensaje de error.
    """
    city = extraer_ciudad(user_input)
    if not city:
        return "Indica una ciudad para consultar el clima."
    
    try:
        # Realizamos una petición GET al servicio wttr.in
        # Usamos el parámetro format=%t para recibir únicamente la temperatura (ej. +25°C)
        response = requests.get(
            f"https://wttr.in/{quote(city)}?format=%t",
            timeout=10,
        )
        
        # Si la respuesta es exitosa (200), devolvemos el texto
        if response.status_code == 200:
            return response.text.strip()
        else:
            return "No se pudo obtener el clima para esa ubicación (Código de error)."
            
    except Exception as e:
        # Manejo de excepciones en caso de fallo en la conexión o timeout
        return f"Error de red al obtener el clima: {e}"