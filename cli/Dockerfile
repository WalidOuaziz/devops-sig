FROM python:3.12-slim

WORKDIR /app
COPY setup.py .
COPY geo_cli/ geo_cli/
RUN pip install --no-cache-dir -e .

ENTRYPOINT ["geo-cli"]
CMD ["--help"]
