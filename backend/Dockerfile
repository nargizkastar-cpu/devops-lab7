FROM python:3.12

WORKDIR /app

RUN pip install pdm "psycopg[binary]"

COPY . .

RUN pdm install --prod && pdm run python -m ensurepip --upgrade && pdm run python -m pip install "psycopg[binary]"

CMD ["pdm", "run", "python3", "-m", "user_backend"]
