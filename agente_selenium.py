import os

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from funciones_agente.obtener_clima import obtener_clima
from funciones_agente.obtener_precio_accion import obtener_precio_accion
from utils.intenciones import detectar_intencion
from utils.sanitizar import sanitizar


def crear_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    )
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver_path = ChromeDriverManager().install()
    binary_name = "chromedriver.exe" if os.name == "nt" else "chromedriver"
    if os.path.basename(driver_path).lower() != binary_name:
        binary_path = os.path.join(os.path.dirname(driver_path), binary_name)
        if os.path.exists(binary_path):
            driver_path = binary_path

    if os.name != "nt":
        os.chmod(driver_path, 0o755)

    return webdriver.Chrome(service=Service(driver_path), options=options)


def procesar_input(user_input):
    """Devuelve la función asociada a la intención detectada, o None."""
    intencion = detectar_intencion(user_input)
    if intencion == "clima":
        return obtener_clima
    if intencion == "acciones":
        return obtener_precio_accion
    return None


def main():
    print(
        "Hola, soy tu asistente virtual con soporte para Selenium. "
        "¿En qué puedo ayudarte hoy? (Escribe 'salir' para terminar)"
    )
    driver = crear_driver()

    try:
        while True:
            try:
                user_input = input("---> ").strip()
                if not user_input:
                    continue

                if user_input.lower() in ["salir", "exit", "quit", "adiós", "adios"]:
                    print(">>> ¡Hasta luego!")
                    break

                funcion_agente = procesar_input(user_input)
                if funcion_agente is None:
                    print(
                        "No entendí tu solicitud. Prueba preguntando por "
                        "el clima o el precio de una acción."
                    )
                    continue

                input_procesado = (
                    sanitizar(user_input)
                    if funcion_agente is obtener_precio_accion
                    else user_input
                )
                respuesta = funcion_agente(driver, input_procesado)
                print(f">>> {respuesta}")

            except KeyboardInterrupt:
                print("\n>>> ¡Hasta luego!")
                break
            except Exception as e:
                print(f">>> Ocurrió un error inesperado: {e}")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
