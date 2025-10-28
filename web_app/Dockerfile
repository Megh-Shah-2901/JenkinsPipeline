FROM python:3.12-slim AS builder

ENV PYTHONUNBUFFERED=1

WORKDIR /wheels

# Copy requirements and build wheels into /wheels
COPY requirements.txt /wheels/requirements.txt

# Install build tools needed to build wheels if required, upgrade pip, then build wheels
RUN apt-get update \
	&& apt-get install -y --no-install-recommends build-essential \
	&& pip install --upgrade pip \
	&& pip wheel --no-cache-dir -r /wheels/requirements.txt -w /wheels \
	&& apt-get purge -y --auto-remove build-essential \
	&& rm -rf /var/lib/apt/lists/*

FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Bring wheels from builder and requirements
COPY --from=builder /wheels /wheels
COPY requirements.txt /app/requirements.txt

# Install only from prebuilt wheels for reproducibility
RUN pip install --no-cache-dir --no-index --find-links /wheels -r /app/requirements.txt

# Copy application code
COPY . /app

EXPOSE 8002

CMD ["python", "app.py"]