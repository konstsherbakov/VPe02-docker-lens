import os
import platform
import re
from decimal import Decimal
from importlib.metadata import version

from flask import Flask, render_template

NUMBER = re.compile(r"[+-]?[0-9]{1,8}(?:\.[0-9]{1,6})?")


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def home():
        return render_template("index.html")


    @app.get("/info")
    def info():
        return {
            "app": "Docker Lens",
            "python_version": platform.python_version(),
            "flask_version": version("Flask"),
            "platform": platform.system(),
            "runtime": os.getenv("APP_RUNTIME", "local"),
        }

    @app.get("/calc/<a>/<b>")
    def calc(a, b):
        if not NUMBER.fullmatch(a) or not NUMBER.fullmatch(b):
            return {
                "error": "invalid_number",
                "message": "Введите числа с 1–8 цифрами до точки и до 6 цифр после неё.",
            }, 400

        total = Decimal(a) + Decimal(b)
        if total == total.to_integral_value():
            return {"result": int(total)}

        # Сумма содержит не более 15 значащих цифр, включая 6 после точки.
        return {"result": float(total)}

    return app


app = create_app()
