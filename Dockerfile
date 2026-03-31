# Start with a Python 3.11 environment
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Install system essentials for PostgreSQL and Playwright
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright and the Chromium browser for your scrapers
RUN playwright install --with-deps chromium

# Copy your entire project into the container
COPY . .

# Tell Docker how to start your FastAPI app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]