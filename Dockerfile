
FROM python:3.11-slim

LABEL description="Binance Futures Trading Bot"
LABEL version="1.0"

WORKDIR /app


ENV PYTHONDONTWRITEBYTECODE=1

ENV PYTHONUNBUFFERED=1
# Set timezone (optional, adjust to your timezone)
ENV TZ=UTC


RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

 
COPY requirements.txt .

 
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

 
# Copy everything except what's in .dockerignore
COPY . .

 
RUN mkdir -p /app/logs

# Create non-root user for security
# Running as root in containers is a security risk
RUN useradd -m -u 1000 botuser && \
    chown -R botuser:botuser /app
USER botuser

# Set the entrypoint
# This allows running: docker run trading-bot account
# Instead of: docker run trading-bot python cli.py account
ENTRYPOINT ["python", "cli.py"]

# Default command (can be overridden)
# If no command specified, show help
CMD ["--help"]
 