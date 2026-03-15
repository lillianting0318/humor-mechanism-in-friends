FROM python:3.11-slim

WORKDIR /app

COPY src/backend/requirements.txt /app/src/backend/requirements.txt

RUN pip install --no-cache-dir -r /app/src/backend/requirements.txt

COPY . /app

# Make /app/src/data point to the repo-level /app/data
RUN ln -s /app/data /app/src/data

WORKDIR /app/src/backend

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]