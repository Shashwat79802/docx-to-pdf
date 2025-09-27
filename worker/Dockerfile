FROM python:3.11-bookworm
WORKDIR /app

# Install LibreOffice and Postgres client
RUN apt-get update && apt-get install -y \
    libreoffice-core libreoffice-writer libreoffice-common libreoffice-java-common \
    postgresql-client \
    && apt-get clean

COPY api/requirements.txt .
RUN pip install -r requirements.txt

 COPY api/app ./app

COPY worker/worker_start.sh /worker_start.sh
RUN chmod +x /worker_start.sh

ENV PYTHONUNBUFFERED=1
CMD ["/worker_start.sh"]
