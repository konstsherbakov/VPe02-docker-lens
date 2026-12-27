# Docker Lens

Учебный проект VPe02, модуль 6. Небольшое приложение на Flask: главная страница, сведения о среде процесса и сложение двух чисел. Оно не требует базы данных, аккаунтов или API-ключей. Запуск через Docker CLI и Compose подтверждён на Linux Engine. [Учебный разбор и вопросы для защиты](LESSON.md) · [Результаты приёмки](QA.md).

## Маршруты

| Запрос | Ответ |
| --- | --- |
| `GET /` | `200`, HTML со ссылками на примеры |
| `GET /info` | `200`, JSON: `app`, `python_version`, `flask_version`, `platform`, `runtime` |
| `GET /calc/2/3` | `200`, `{"result":5}` |
| `GET /calc/0.1/0.2` | `200`, `{"result":0.3}` |
| `GET /calc/nope/3` | `400`, JSON с `error: invalid_number` и объяснением |
| `GET /calc/2` | `404`: не хватает сегмента URL, поэтому маршрут не совпал |

У числа может быть знак `+` или `-`, от 1 до 8 цифр до точки и от 1 до 6 после точки, если дробная часть есть. Используются цифры `0–9`. Пробелы, запятые, экспоненты, `NaN` и бесконечность не принимаются. Сложение выполняется через `Decimal`; `result` — число, не строка. `/info` не раскрывает весь набор переменных окружения. `runtime` — метка, заданная в конфигурации запуска, а не самостоятельный детектор Docker.

## Подготовка

На Windows откройте PowerShell в корне проекта. Для контейнерного запуска нужны Docker Desktop, рабочий Linux Engine и Docker Compose. `docker version` должен показать **Client и Server**, а `docker compose version` — версию Compose. Если установлен только Docker Desktop, но отсутствует WSL, см. [инструкции Microsoft](https://learn.microsoft.com/windows/wsl/install) и [документацию Docker по WSL 2](https://docs.docker.com/desktop/features/wsl/).

## Вариант 1: Docker CLI

Первая команда собирает образ, вторая запускает из него один контейнер. `-p` направляет запросы с порта `8080` на компьютере на порт `8000` внутри контейнера. `127.0.0.1` ограничивает доступ с хоста локальными подключениями.

```powershell
docker build -t docker-lens:vpe02 .
docker run -d --rm --name docker-lens-vpe02 -p 127.0.0.1:8080:8000 docker-lens:vpe02
```

Проверьте состояние и ответы. Docker выполняет `HEALTHCHECK` периодически; после старта статус может быть `starting`, прежде чем станет `healthy`.

```powershell
docker inspect --format '{{.State.Health.Status}}' docker-lens-vpe02
curl.exe -i http://127.0.0.1:8080/
curl.exe -i http://127.0.0.1:8080/info
curl.exe -i http://127.0.0.1:8080/calc/2/3
curl.exe -i http://127.0.0.1:8080/calc/nope/3
```

Откройте [главную страницу](http://127.0.0.1:8080/) в браузере и пройдите по ссылкам. `/info` при запуске по этому рецепту ожидаемо покажет `platform: Linux` и `runtime: container`. Команда ниже остановит **только** этот учебный контейнер; `--rm` удалит его после остановки, но оставит образ.

```powershell
docker stop docker-lens-vpe02
```

## Вариант 2: Docker Compose

Остановите контейнер из варианта 1, если он ещё занимает `8080`. `config` проверяет файл и показывает итоговую конфигурацию; `up --build --wait` собирает образ, запускает сервис `web` и ждёт готовности. `down` останавливает и удаляет ресурсы только указанного Compose-проекта.

```powershell
docker compose -p vpe02-docker-lens config
docker compose -p vpe02-docker-lens up --build --wait --wait-timeout 90
docker compose -p vpe02-docker-lens ps
curl.exe -i http://127.0.0.1:8080/info
docker compose -p vpe02-docker-lens down
```

Если порт `8080` занят другим проектом, не останавливайте его. Перед `up` задайте в том же PowerShell `$env:DOCKER_LENS_PORT = '8081'` и проверяйте `http://127.0.0.1:8081/`.

## Локальный запуск без Docker и автотесты

Python 3.14 создаёт изолированное окружение, `pip` ставит зависимости, `unittest` выполняет тесты. Последняя команда запускает сервер разработки только на компьютере. Остановите его через Ctrl+C. Gunicorn предназначен для запуска внутри Linux-контейнера.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1 --port 8080
```

## Где что лежит

- `app.py` — создание Flask-приложения, маршруты и проверка чисел; `templates/index.html` — главная страница.
- `tests/test_app.py` — автотесты на тестовом клиенте Flask, без сетевого порта.
- `requirements.txt` — зависимости Python; `Dockerfile` — сборка и команда запуска; `docker-compose.yml` — конфигурация сервиса.
- `.dockerignore` пропускает в контекст сборки только необходимые файлы. `.gitignore` исключает локальное окружение, секреты и кэш из Git.
