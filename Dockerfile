# Kharagpur Data Science Hackathon - Track A
# Dockerfile for Pathway-based backstory consistency evaluation

FROM pathwaycom/pathway:latest

# Install system dependencies for transformers/cv2
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY src/ ./src/
COPY data/ ./data/
COPY .env .env

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV GEMINI_API_KEY=${GEMINI_API_KEY}

# Run the pipeline
ENTRYPOINT ["python", "src/main.py"]
