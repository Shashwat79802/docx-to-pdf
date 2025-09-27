from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class FileStatusOut(BaseModel):
    filename: str
    status: str
    error_message: Optional[str] = None


class JobStatusOut(BaseModel):
    job_id: str
    status: str
    created_at: datetime
    download_url: Optional[str] = None
    files: List[FileStatusOut]
