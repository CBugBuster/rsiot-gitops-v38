FROM python:3.12-alpine

ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    PORT=8118 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app
COPY main.py /app/main.py

RUN addgroup -S app && adduser -S -G app -u 10001 app \
    && chown -R app:app /app
USER 10001:10001

EXPOSE 8118
HEALTHCHECK --interval=20s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8118/health/live', timeout=2)" || exit 1

CMD ["python", "-u", "main.py"]
