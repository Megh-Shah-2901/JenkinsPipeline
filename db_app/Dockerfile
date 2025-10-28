FROM python:3.12-slim AS builder

ENV PYTHONUNBUFFERED=1

WORKDIR /wheels

COPY requirements.txt /wheels/requirements.txt

RUN apt-get update \
	&& apt-get install -y --no-install-recommends build-essential \
	&& pip install --upgrade pip \
	&& pip wheel --no-cache-dir -r /wheels/requirements.txt -w /wheels \
	&& apt-get purge -y --auto-remove build-essential \
	&& rm -rf /var/lib/apt/lists/*

FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /wheels /wheels
COPY requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir --no-index --find-links /wheels -r /app/requirements.txt

COPY . /app

# Remove any committed sqlite DB that might be present in the source tree so
# the image starts with a clean DB. Tests expect an empty DB when they set a
# temporary SQLALCHEMY_DATABASE_URI and call create_all().
RUN rm -f /app/predictions.db || true

EXPOSE 8001

CMD ["python", "app.py"]