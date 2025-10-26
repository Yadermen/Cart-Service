FROM tiangolo/uvicorn-gunicorn-fastapi:python3.10

WORKDIR /app
ENV TMPDIR=/app/tmp
ENV PYTHONPATH=/app

RUN mkdir -p /app/tmp && chmod 777 /app/tmp

COPY ./requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt


COPY ./alembic /app/alembic

COPY ./app /app/app

CMD ["sh", "entrypoint.sh"]
