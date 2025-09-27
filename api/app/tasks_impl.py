import os, subprocess
from celery.utils.log import get_task_logger
from .tasks import celery
from app.db import SessionLocal
from app import models, utils, config

logger = get_task_logger(__name__)
settings = config.settings


def convert_docx_to_pdf(input_path: str, output_dir: str):
    tmp_profile = f"/tmp/libreoffice_{os.getpid()}"
    os.makedirs(tmp_profile, exist_ok=True)
    cmd = ["soffice", "--headless", "--nologo", "--nodefault", "--nofirststartwizard", "--norestore", "--nolockcheck", f"-env:UserInstallation=file://{tmp_profile}", "--convert-to", "pdf", "--outdir", output_dir, input_path]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise Exception(proc.stderr or proc.stdout)
    return True


@celery.task(name="app.convert_files_batch")
def convert_files_batch(job_id, filenames):
    for fname in filenames:
        convert_file.apply_async((job_id, fname))


@celery.task(name="app.convert_file", bind=True, max_retries=3, default_retry_delay=10)
def convert_file(self, job_id: str, filename: str):
    db = SessionLocal()
    try:
        # logger.info('------------------------ inside convert file')
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        jf = db.query(models.JobFile).filter(models.JobFile.job_id == job_id, models.JobFile.filename == filename).first()
        # logger.info(f'1------------------------{job}, {jf}')
        if not job or not jf:
            # logger.info('------------------------job not found')
            return
        # logger.info('1------------------------found')

        if not filename.lower().endswith(".docx"):
            jf.status = models.JobStatus.FAILED
            jf.error_message = "Unsupported file type"
            db.commit()
            return

        jf.status = models.FileStatus.IN_PROGRESS
        db.commit()
        base, input_dir, output_dir = utils.ensure_job_dirs(job_id)
        input_file = os.path.join(input_dir, filename)
        logger.info(f'2-------------------------{input_file}')
        # logger.info('2------------------------input file')
        if not os.path.exists(input_file):
            jf.status = models.FileStatus.FAILED
            jf.error_message = "Input file missing"
            db.commit()
            return
        try:
            # logger.info('------------------------ just converting')
            convert_docx_to_pdf(input_file, output_dir)
            # logger.info('------------------------ converted')
            jf.status = models.FileStatus.COMPLETED
            jf.error_message = None
            os.remove(input_file)
        except Exception as e:
            # logger.info('1------------------Some error occuurred')
            logger.info(f'1------------------Some error occuurred {e}')
            jf.status = models.FileStatus.FAILED
            jf.error_message = str(e)
        db.commit()
    except Exception as exc:
        logger.info(f'-----------------------Some error occurred {exc}')
        try:
            self.retry(exc=exc)
        except Exception:
            logger.exception("Failed converting file and retries exhausted")
    finally:
        db.close()

@celery.task(name="app.monitor_job")
def monitor_job(job_id: str):
    db = SessionLocal()
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        db.close(); return
    pending = db.query(models.JobFile).filter(models.JobFile.job_id==job_id).filter(models.JobFile.status.in_([models.FileStatus.PENDING, models.FileStatus.IN_PROGRESS])).count()
    if pending > 0:
        monitor_job.apply_async((job_id,), countdown=5)
        db.close(); return

    try:
        archive_path = utils.make_archive_for_job(job_id)
        job.archive_path = archive_path
        job.status = models.JobStatus.COMPLETED
    except Exception as e:
        job.status = models.JobStatus.FAILED
        job.error_message = str(e)
    db.commit()
    db.close()
