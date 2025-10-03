FROM python:3.12.6-slim-bookworm AS builder
  
  WORKDIR /app
  
  # Prevent Python from writing .pyc files and enable unbuffered output
  ENV PYTHONDONTWRITEBYTECODE=1 \
      PYTHONUNBUFFERED=1
  
  # Install system dependencies for building some Python packages
  RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential \
      && rm -rf /var/lib/apt/lists/*
  
  # Copy requirements and install
  COPY requirements.txt ./
  RUN pip install --upgrade pip setuptools wheel && pip install --no-cache-dir -r requirements.txt
  
  # Download required NLTK data (punkt and punkt_tab) into a shared location
  ENV NLTK_DATA=/usr/local/share/nltk_data
  RUN python -m nltk.downloader -d $NLTK_DATA punkt punkt_tab

# ----------------------
# Runtime stage (no build tools)
FROM python:3.12.6-slim-bookworm AS runtime

# Update OS packages to latest security patches in runtime image
RUN apt-get update && apt-get upgrade -y --no-install-recommends && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Prevent Python from writing .pyc files and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Bring in installed packages and NLTK data from builder
COPY --from=builder /usr/local /usr/local
ENV NLTK_DATA=/usr/local/share/nltk_data
  
# Copy application code
COPY . .
  
# Create non-root user and adjust ownership
RUN useradd -m appuser && chown -R appuser:appuser /app
  
EXPOSE 5000
  
# Run Flask app
USER appuser
CMD ["python", "app.py"]