FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir streamlit==1.41.1 requests==2.32.3 pandas==2.2.3 numpy==1.26.4 pyarrow==18.1.0
COPY frontend/ /app/frontend/
ENV PYTHONUNBUFFERED=1
EXPOSE 10000
CMD ["sh","-c","exec streamlit run frontend/app.py --server.address 0.0.0.0 --server.port ${PORT:-10000} --server.headless true --browser.gatherUsageStats false"]
