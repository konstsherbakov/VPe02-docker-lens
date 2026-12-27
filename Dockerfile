FROM python:3.14-slim

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY templates/ templates/

ENV APP_RUNTIME=container
USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/info', timeout=3).close()"]

CMD ["gunicorn", "--no-control-socket", "--bind", "0.0.0.0:8000", "app:app"]
