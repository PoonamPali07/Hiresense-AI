
from app.resume_parser import extract_resume_text
from fastapi import FastAPI, UploadFile, File, HTTPException
import os
import shutil
from app.nlp_processor import analyze_resume
from pydantic import BaseModel, Field
from app.job_matcher import match_resume_to_job
from app.database import create_table, save_candidate
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")
app = FastAPI(
    title="Intelligent Resume Screening System"
)
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

# Initialize database
create_table()

class JobDescriptionRequest(BaseModel):

    job_description: str = Field(
        min_length=10,
        description="Enter the complete job description"
    )


# Create uploads folder
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.get("/")
async def home():
    return FileResponse(
        os.path.join(TEMPLATE_DIR, "index.html")
    )
    


# Single Resume Upload API
@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):

    # Check file extension
    allowed_extensions = [".pdf", ".docx"]

    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are allowed"
        )

    # Save uploaded file
    file_path = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "Resume uploaded successfully",
        "filename": file.filename
    }

# Resume Text Extraction API

@app.get("/extract-resume/{filename}")
def extract_resume(filename: str):

    # Prevent directory traversal
    if os.path.basename(filename) != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    # Get file path
    file_path = os.path.join("uploads", filename)

    # Check whether file exists
    if not os.path.isfile(file_path):
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    try:
        # Extract resume text
        extracted_text = extract_resume_text(file_path)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No selectable text found. This may be a scanned PDF."
            )

        return {
            "filename": filename,
            "extracted_text": extracted_text,
            "message": "Text extracted successfully"
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Unable to extract resume text"
        )

# NLP Resume Analysis API

@app.get("/analyze-resume/{filename}")
def analyze_resume_api(filename: str):

    # Prevent directory traversal
    if os.path.basename(filename) != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    file_path = os.path.join("uploads", filename)

    # Check file existence
    if not os.path.isfile(file_path):
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    try:

        # Extract text from resume
        extracted_text = extract_resume_text(file_path)

        # Perform NLP analysis
        analysis = analyze_resume(extracted_text)

        return {
            "filename": filename,
            "analysis": analysis,
            "message": "Resume analyzed successfully"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Resume analysis failed"
        )

# Job Description Matching API


# Job Matching API with Database Saving

@app.post("/match-resume/{filename}")
def match_resume(
    filename: str,
    request: JobDescriptionRequest
):

    # Validate filename
    if os.path.basename(filename) != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    file_path = os.path.join("uploads", filename)

    # Check resume existence
    if not os.path.isfile(file_path):
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    try:

        # Extract resume text
        extracted_text = extract_resume_text(file_path)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="Resume contains no extractable text"
            )

        # Extract candidate information
        candidate_info = analyze_resume(extracted_text)

        # Get job description
        job_description = request.job_description

        # Perform job matching
        result = match_resume_to_job(
            extracted_text,
            job_description
        )

        # Prepare data for database
        candidate_data = {
            "resume_filename": filename,
            "email": candidate_info["email"],
            "phone": candidate_info["phone"],
            "skills": candidate_info["skills"],
            "job_description": job_description,
            "text_similarity": result["text_similarity"],
            "skill_score": result["skill_score"],
            "overall_match": result["overall_match"],
            "matched_skills": result["matched_skills"],
            "missing_skills": result["missing_skills"]
        }

        # Save results in SQLite
        candidate_id = save_candidate(candidate_data)

        return {
            "candidate_id": candidate_id,
            "filename": filename,
            "job_matching_result": result,
            "message": "Resume matched and saved successfully"
        }

    except HTTPException:
        raise

    except Exception as e:
        print("Database or matching error:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Resume matching or database saving failed"
        )
