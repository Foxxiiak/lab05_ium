# Druga usluga - lekka wizualizacja bez bibliotek ML.
FROM python:3.11-slim
WORKDIR /app
COPY server.py .
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "-u", "server.py"]
