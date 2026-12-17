FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY brain ./brain
# Run with: docker run -p 127.0.0.1:8000:8000 second-brain
CMD ["uvicorn", "--factory", "brain.api:create_app", "--host", "0.0.0.0", "--port", "8000"]
