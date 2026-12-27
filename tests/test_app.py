import os
import platform
import unittest
from importlib.metadata import version
from unittest.mock import patch

from app import app, create_app


class HomeTests(unittest.TestCase):
    def test_russian_page(self):
        response = app.test_client().get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "text/html")
        html = response.get_data(as_text=True)
        for tag in ('lang="ru"', "<main>", "<h1>", "Docker Lens"):
            self.assertIn(tag, html)
        for path in ("/info", "/calc/2/3", "/calc/nope/3"):
            self.assertIn(f'href="{path}"', html)


class InfoTests(unittest.TestCase):
    def test_allowed_fields_and_runtime(self):
        for environment, runtime in (({}, "local"), ({"APP_RUNTIME": "container"}, "container")):
            with self.subTest(runtime=runtime):
                with patch.dict(os.environ, environment, clear=True):
                    os.environ["SECRET_TOKEN"] = "private-value"
                    response = create_app().test_client().get("/info")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.get_json(), {
                    "app": "Docker Lens",
                    "python_version": platform.python_version(),
                    "flask_version": version("Flask"),
                    "platform": platform.system(),
                    "runtime": runtime,
                })


class CalcTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_sums_and_types(self):
        for path, expected in (
            ("2/3", 5),
            ("-7/+2", -5),
            ("0.1/0.2", 0.3),
            ("0.25/0.75", 1),
            ("99999999.999999/-99999999.999999", 0),
            ("99999999.999999/99999999.999999", 199999999.999998),
            ("00000001/0.000001", 1.000001),
        ):
            with self.subTest(path=path):
                response = self.client.get(f"/calc/{path}")
                self.assertEqual(response.status_code, 200)
                data = response.get_json()
                self.assertEqual(data, {"result": expected})
                self.assertIs(type(data["result"]), type(expected))

    def test_invalid_operands(self):
        for value in ("nope", "123456789", "1.1234567", "1e2", "NaN", "Inf",
                      "1,2", " 1", "1%0A", "1_2", "١", ".5", "1.", "+", "--1"):
            for path in (f"{value}/3", f"3/{value}"):
                with self.subTest(path=path):
                    response = self.client.get(f"/calc/{path}")
                    self.assertEqual(response.status_code, 400)
                    self.assertEqual(response.get_json(), {
                        "error": "invalid_number",
                        "message": "Введите числа с 1–8 цифрами до точки и до 6 цифр после неё.",
                    })

    def test_missing_operand(self):
        self.assertEqual(self.client.get("/calc/2").status_code, 404)
