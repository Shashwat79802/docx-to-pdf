import uuid, os, time
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from .db import SessionLocal, engine
from . import models, schemas, utils
from .tasks import celery
from .config import settings

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Docx-to-PDF Bulk Converter API", version="1.0")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/api/v1/jobs", status_code=202)
async def submit_job(zip_file: UploadFile = File(...)):
    if zip_file.content_type not in ("application/zip", "application/x-zip-compressed"):
        raise HTTPException(400, "Upload must be a zip file containing DOCX files.")
    job_id = str(uuid.uuid4())

    try:
        start_time = time.perf_counter()
        input_dir = utils.save_upload_and_extract_zip(zip_file, job_id)
        elapsed = time.perf_counter() - start_time
        print(f"0 {elapsed:.2f}s")
    except Exception as e:
        raise HTTPException(400, f"Invalid zip: {e}")

    docx_files = []
    for root, _, files in os.walk(input_dir):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), input_dir)
            docx_files.append(rel)

    if not docx_files:
        raise HTTPException(400, "No .docx files found in uploaded zip.")

    db: Session = next(get_db())
    job = models.Job(id=job_id, status=models.JobStatus.PENDING, file_count=len(docx_files))
    db.add(job)
    db.commit()
    db.refresh(job)


    file_records = [
        models.JobFile(job_id=job_id, filename=fname, status=models.FileStatus.PENDING)
        for fname in docx_files
    ]
    db.bulk_save_objects(file_records)
    db.commit()

    celery.send_task("app.convert_files_batch", args=[job_id, docx_files])
    celery.send_task("app.monitor_job", args=[job_id])

    return {"job_id": job_id, "file_count": len(docx_files)}


@app.get("/api/v1/jobs/{job_id}", response_model=schemas.JobStatusOut)
def get_job_status(job_id: str):
    db: Session = next(get_db())
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    files = [
        {"filename": f.filename, "status": f.status.value, "error_message": f.error_message}
        for f in job.files
    ]
    download_url = None
    if job.status == models.JobStatus.COMPLETED and job.archive_path:
        download_url = f"{settings.BASE_URL}/api/v1/jobs/{job_id}/download"
    return {
        "job_id": job.id,
        "status": job.status.value,
        "created_at": job.created_at,
        "download_url": download_url,
        "files": files,
    }

@app.get("/api/v1/jobs/{job_id}/download")
def download_archive(job_id: str):
    db: Session = next(get_db())
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(404, "Job not found")
    if job.status != models.JobStatus.COMPLETED or not job.archive_path:
        raise HTTPException(404, "Archive not ready")
    archive_full_path = job.archive_path
    if not os.path.exists(archive_full_path):
        raise HTTPException(404, "Archive file missing on disk")
    return FileResponse(path=archive_full_path, media_type="application/zip", filename=os.path.basename(archive_full_path))
