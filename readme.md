# Resollect Docx-PDF Converter

A FastAPI-based service for batch converting DOCX files to PDF using LibreOffice, with Celery for background processing and PostgreSQL/Redis for storage and task management.

## Folder Structure

```
docx-pdf-converter/
├── docker-compose.yml
├── readme.md
├── api/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── config.py
│       ├── db.py
│       ├── main.py
│       ├── models.py
│       ├── schemas.py
│       ├── tasks_impl.py
│       ├── tasks.py
│       └── utils.py
└── worker/
    ├── Dockerfile
    └── worker_start.sh
```

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)
- Internet access to pull base images

## Installation & Running

1. **Clone the repository**
   ```bash
   git clone https://github.com/Shashwat79802/docx-to-pdf.git
   ```

2. **Build and start all services**
   ```bash
   docker compose up --build
   ```

   This will start:
   - **PostgreSQL** (database)
   - **Redis** (task broker)
   - **API server** (FastAPI, port 8000)
   - **Worker** (Celery background tasks)

3. **Access the API**
   - Open [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive Swagger UI.


## Environment Variables

You can override defaults in `docker-compose.yml` or via a `.env` file:

- `DATABASE_URL` (default: `postgresql://postgres:postgres@db:5432/resollect`)
- `REDIS_URL` (default: `redis://redis:6379/0`)
- `DATA_DIR` (default: `/data`)
- `BASE_URL` (default: `http://localhost:8000`)

## Development

- API code is in `api/app/`
- Worker code is in `worker/`
- Dockerfiles for API and Worker are in their respective folders.
