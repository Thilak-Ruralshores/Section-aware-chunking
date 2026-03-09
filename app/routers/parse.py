# app/routers/parse.py

from fastapi import APIRouter, UploadFile, File, HTTPException
import tempfile
import os

from app.services.parser.orchestrator import parse_pdf

router = APIRouter()

@router.post("/parse")
async def parse(file: UploadFile = File(...)):
    """
    Receives PDF as multipart/form-data,
    writes to temp path, passes path to parser.
    """

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    try:
        # Create temp file
        suffix = os.path.splitext(file.filename)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            contents = await file.read()
            tmp.write(contents)
            tmp_path = tmp.name

        # Call your existing path-based parser
        sections = parse_pdf(pdf_path=tmp_path)

        return {"section_blocks": sections}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Optional cleanup (recommended)
        try:
            if 'tmp_path' in locals() and os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass
