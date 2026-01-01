FROM python:3.10-slim

WORKDIR /app

# Install system dependencies if needed
RUN pip install --no-cache-dir --upgrade pip

# Copy requirements and install
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . /app/cncf_chatbot

# Environment variables
ENV USE_LLM=true
ENV GPT4ALL_MODEL_NAME=ggml-gpt4all-j-v1.3-groovy.bin
ENV GPT4ALL_MODEL_PATH=/models

EXPOSE 8000

CMD ["uvicorn", "cncf_chatbot.app:app", "--host", "0.0.0.0", "--port", "8000"]
