FROM python:3.10-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/opt/huggingface \
    TOKENIZERS_PARALLELISM=false \
    OMP_NUM_THREADS=2 \
    MKL_NUM_THREADS=2 \
    PORT=8000

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# PyTorch para CPU, sin dependencias CUDA.
RUN pip install --upgrade pip \
    && pip install torch --index-url https://download.pytorch.org/whl/cpu \
    && pip install -r requirements.txt \
    && pip check

COPY . .

# Construir el indice RAG y descargar el modelo de embeddings.
RUN python main.py indexar

# Verificar que el indice contiene documentos.
RUN python -c "from src.index import obtener_coleccion; n = obtener_coleccion().count(); assert n > 0; print('Fragmentos indexados:', n)"

# Utilizar el modelo descargado durante la construccion.
ENV HF_HUB_OFFLINE=1

EXPOSE 8000

CMD ["sh", "-c", "exec python -m uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]