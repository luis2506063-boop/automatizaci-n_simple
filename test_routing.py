from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import MagicMock, patch

from agente_selenium import procesar_input
from funciones_agente.obtener_clima import extraer_ciudad, obtener_clima
from funciones_agente.obtener_precio_accion import (
    COMPANY_TICKERS,
    obtener_precio_accion,
    resolver_ticker,
)
from main import chatbot
from utils.intenciones import detectar_intencion
from utils.sanitizar import sanitizar


class RoutingTests(unittest.TestCase):
    def test_detects_accents_and_common_phrases(self):
        self.assertEqual(
            detectar_intencion("¿Cuál es el precio de una acción de Microsoft?"),
            "acciones",
        )
        self.assertEqual(
            detectar_intencion("¿Cómo está el clima en Oaxaca?"),
            "clima",
        )
        self.assertEqual(
            detectar_intencion("¿A qué grado está Ciudad de México?"),
            "clima",
        )
        self.assertIsNone(detectar_intencion("cuéntame un chiste"))

    def test_sanitizes_natural_stock_queries(self):
        self.assertEqual(sanitizar("dime el precio de Apple"), "apple")
        self.assertEqual(
            sanitizar("¿Cuál es el precio de una acción de Microsoft?"),
            "microsoft",
        )
        self.assertEqual(sanitizar("TSLA"), "tsla")
        self.assertEqual(COMPANY_TICKERS[sanitizar("precio de Tesla")], "TSLA")
        self.assertEqual(resolver_ticker("precio de Microsoft"), "MSFT")
        self.assertEqual(resolver_ticker("precio de WALMEX.MX"), "WALMEX.MX")

    def test_extracts_city_without_removing_words_inside_its_name(self):
        self.assertEqual(
            extraer_ciudad("¿Cuál es la temperatura actual en Ciudad de México?"),
            "Ciudad de México",
        )
        self.assertEqual(
            extraer_ciudad("clima en San Juan de los Lagos"),
            "San Juan de los Lagos",
        )
        self.assertEqual(
            extraer_ciudad("¿A qué grado está la ciudad de México?"),
            "ciudad de México",
        )
        self.assertEqual(
            extraer_ciudad("¿Qué temperatura hace en Ciudad de México?"),
            "Ciudad de México",
        )

    def test_selenium_agent_routes_without_starting_a_browser(self):
        self.assertIs(
            procesar_input("precio de Tesla"),
            obtener_precio_accion,
        )
        self.assertIs(
            procesar_input("temperatura en Madrid"),
            obtener_clima,
        )

    def test_main_prints_price_for_a_natural_language_query(self):
        close_values = MagicMock()
        close_values.iloc.__getitem__.return_value = 123.45
        history = MagicMock()
        history.empty = False
        history.__getitem__.return_value = close_values
        output = StringIO()

        with patch("funciones_agente.obtener_precio_accion.yf.Ticker") as ticker:
            ticker.return_value.history.return_value = history
            ticker.return_value.fast_info.get.return_value = "USD"
            with patch(
                "builtins.input",
                side_effect=[
                    "¿Cuál es el precio de una acción de Microsoft?",
                    "salir",
                ],
            ):
                with redirect_stdout(output):
                    chatbot()

        ticker.assert_called_once_with("MSFT")
        self.assertIn("Precio de MSFT: 123.45 USD", output.getvalue())

    def test_price_includes_ticker_and_yfinance_currency(self):
        close_values = MagicMock()
        close_values.iloc.__getitem__.return_value = 64.32
        history = MagicMock()
        history.empty = False
        history.__getitem__.return_value = close_values

        with patch("funciones_agente.obtener_precio_accion.yf.Ticker") as ticker:
            ticker.return_value.history.return_value = history
            ticker.return_value.fast_info.get.return_value = "MXN"

            result = obtener_precio_accion(None, "precio de WALMEX.MX")

        ticker.assert_called_once_with("WALMEX.MX")
        self.assertEqual(result, "Precio de WALMEX.MX: 64.32 MXN")

    def test_main_answers_a_natural_temperature_question(self):
        response = MagicMock(status_code=200, text="+23°C")
        output = StringIO()

        with patch(
            "funciones_agente.obtener_clima.requests.get",
            return_value=response,
        ) as request:
            with patch(
                "builtins.input",
                side_effect=[
                    "¿A qué grado está la ciudad de México?",
                    "salir",
                ],
            ):
                with redirect_stdout(output):
                    chatbot()

        request.assert_called_once_with(
            "https://wttr.in/ciudad%20de%20M%C3%A9xico?format=%t",
            timeout=10,
        )
        self.assertIn("+23°C", output.getvalue())


if __name__ == "__main__":
    unittest.main()
