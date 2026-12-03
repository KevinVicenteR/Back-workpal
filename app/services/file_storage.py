import os
import shutil
import uuid

from fastapi import HTTPException, UploadFile, status

MEDIA_DIR = "app/media"
IMAGE_EXTENSIONS = {"image/jpeg": ".jpg", "image/png": ".png"}
MAX_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
CHUNK_SIZE = 1024 * 1024



def ensure_media_dir() -> None:
    os.makedirs(MEDIA_DIR, exist_ok=True)

def save_uploaded_image(file: UploadFile) -> dict:
    extension = IMAGE_EXTENSIONS.get(file.content_type)
    if extension is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato no soportado"
        )

    ensure_media_dir()
    filename = f"{uuid.uuid4()}{extension}"
    file_path = os.path.join(MEDIA_DIR, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer, length=CHUNK_SIZE)

    size = os.path.getsize(file_path)
    if size > MAX_MB * 1024 * 1024:
        os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Archivo demasiado grande (maximo {MAX_MB}MB)"
        )

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "url": f"/media/{filename}",
    }