FROM python:3.11-slim
WORKDIR /app
COPY requirements-runtime.txt .
RUN pip install --no-cache-dir -r requirements-runtime.txt
COPY . .
RUN python data/generate.py --rows 20000 && python -m ml.train && python -m ml.explain
EXPOSE 10000
CMD ["sh","-c","exec python -m uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
