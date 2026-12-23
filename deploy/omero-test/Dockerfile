FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY deploy/omero-test/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY data/lexicon /app/data/lexicon
COPY data/expressions /app/data/expressions
COPY data/uncertain.tsv /app/data/uncertain.tsv
COPY docs/grammar.md docs/translation.md docs/translator.md /app/docs/
COPY deploy/omero-test/app /app/app
RUN useradd --system --uid 10001 --create-home starpon && chown -R starpon:starpon /app
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
