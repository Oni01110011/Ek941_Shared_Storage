FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY image_processor.py .
COPY benchmark.py .

# Default command
CMD ["python", "image_processor.py"]
