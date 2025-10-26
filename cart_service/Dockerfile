FROM tiangolo/uvicorn-gunicorn-fastapi:python3.10

WORKDIR /app
ENV TMPDIR=/app/tmp

RUN mkdir -p /app/tmp && chmod 777 /app/tmp

COPY ./requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY ./app /app/app

CMD ["sh", "entrypoint.sh"]
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]