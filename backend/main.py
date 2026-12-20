
from pathlib import Path
import sys
import io

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

# Make the project root importable
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from src.predict import predict_image

app = FastAPI(
    title="Brain MRI Tumor Classification API",
    description=(
        "Educational image-classification API. "
        "It is not a medical diagnostic service."
    ),
    version="1.0.0",
)

# Development configuration. Restrict origins before deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Brain MRI classification API is running",
        "docs": "/docs",
        "warning": "For educational use only; not for diagnosis."
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if file.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(
            status_code=415,
            detail="Upload a JPG, PNG, or WebP image."
        )

    # Limit uploads to 10 MB
    content = await file.read(10 * 1024 * 1024 + 1)

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image must be 10 MB or smaller."
        )

    try:
        with Image.open(io.BytesIO(content)) as image:
            image.verify()

        # Save temporarily for the existing prediction function
        temp_dir = PROJECT_DIR / "data" / "temporary"
        temp_dir.mkdir(parents=True, exist_ok=True)

        temp_path = temp_dir / "uploaded_image"
        temp_path.write_bytes(content)

        try:
            result = predict_image(temp_path)
        finally:
            temp_path.unlink(missing_ok=True)

        return {
            **result,
            "notice": (
                "Educational model output only. "
                "Not a medical diagnosis."
            )
        }

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid image."
        )
