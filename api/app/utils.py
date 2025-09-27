import os, zipfile, uuid, shutil
from .config import settings


def ensure_job_dirs(job_id: str):
    base = os.path.join(settings.DATA_DIR, "jobs", job_id)
    input_dir = os.path.join(base, "input")
    output_dir = os.path.join(base, "output")
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    return base, input_dir, output_dir


def save_upload_and_extract_zip(upload_file, job_id: str):
    base, input_dir, output_dir = ensure_job_dirs(job_id)
    zip_path = os.path.join(base, "uploaded.zip")

    with open(zip_path, "wb") as f:
        for chunk in iter(lambda: upload_file.file.read(1024 * 1024), b""):
            f.write(chunk)

    with zipfile.ZipFile(zip_path, "r") as z:
        # safe_extract(z, input_dir)
        z.extractall(input_dir)

    os.remove(zip_path)

    return input_dir


def safe_extract(zf, path):
    for member in zf.namelist():
        member_path = os.path.realpath(os.path.join(path, member))
        if not member_path.startswith(os.path.realpath(path)):
            raise Exception("Unsafe zip file")
    zf.extractall(path)


def make_archive_for_job(job_id: str):
    base = os.path.join(settings.DATA_DIR, "jobs", job_id)
    output_dir = os.path.join(base, "output")
    archive_path = os.path.join(base, f"{job_id}_pdfs.zip")
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(output_dir):
            for f in files:
                if f.lower().endswith(".pdf"):
                    full = os.path.join(root, f)
                    arcname = os.path.relpath(full, output_dir)
                    z.write(full, arcname)
    shutil.rmtree(output_dir, ignore_errors=True)
    return archive_path
