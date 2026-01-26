FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

# Copy pipeline code
COPY etl_pipeline/ ./etl_pipeline/
COPY example_data/ ./example_data/

# Set Python path
ENV PYTHONPATH=/app

# Default command
CMD ["python", "etl_pipeline/pipeline.py"]
