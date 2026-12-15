# Obraz treningowy ML - laboratorium 5
FROM python:3.11-slim
WORKDIR /app
# Checkout GitHub Actions wymaga git w kontenerze joba.
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# Oddzielna warstwa zaleznosci dla Docker cache.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Moduly pipeline'u, plik konfiguracyjny - wzor i serwer statusu.
COPY data_prep.py train.py evaluate.py pipeline.py prepare_data.py train_model.py evaluate_model.py .env.example ./
EXPOSE 5000

# Zadanie 1: domyslnie uruchamia tylko trening.
# W docker compose polecenie jest nadpisywane przez pipeline.py.
CMD ["python", "train.py"]
