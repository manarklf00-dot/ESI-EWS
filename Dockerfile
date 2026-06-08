FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY run_pipeline.py export_static_data.py ./

ENV PYTHONPATH=/app
ENV ESI_REFRESH_ON_START=true
ENV ESI_REFRESH_DAY=fri
ENV ESI_REFRESH_HOUR=12

EXPOSE 8000

CMD ["uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
