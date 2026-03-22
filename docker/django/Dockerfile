FROM python:3.11-slim-bookworm
# Do NOT create .pyc files
ENV PYTHONDONTWRITEBYTECODE=1 
# It forces Python to print logs immediately.       
ENV PYTHONUNBUFFERED=1

# Install only what you need
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     build-essential \
#     libpq-dev \
#     && rm -rf /var/lib/apt/lists/*
WORKDIR /app

# Install Python dependencies
COPY requirements/base.txt .
RUN pip install --no-cache-dir -r base.txt

COPY . .

CMD ["python","manage.py","runserver","0.0.0.0:8000"]