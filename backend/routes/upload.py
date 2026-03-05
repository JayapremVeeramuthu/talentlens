"""
TalentLens – Resume Upload & Processing Route
"""
import io
import uuid
from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from typing import Optional
from models import UploadResponse
from resume_processor import extract_resume_text
from skill_extractor import extract_skills
from skill_matcher import match_skills
import firebase_service as fs
from auth import verify_token
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Depends

router = APIRouter(prefix="/api", tags=["Upload"])


@router.post("/upload", response_model=UploadResponse)
async def upload_resume(
    resume: UploadFile = File(...),
    name: str          = Form(...),
    email: str         = Form(...),
    phone: str         = Form(""),
    education: str     = Form(""),
    experience: str    = Form(""),
    job_role_id: str   = Form(...),
    user: dict         = Depends(verify_token),
):
    # ── Validate file type ──────────────────────────────────────────────────
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    file_bytes = await resume.read()

    if len(file_bytes) > 10 * 1024 * 1024:  # 10MB limit
        raise HTTPException(status_code=400, detail="File too large. Max size is 10MB.")

    # ── Duplicate detection ─────────────────────────────────────────────────
    file_hash = fs.compute_file_hash(file_bytes)
    if fs.check_duplicate(email, file_hash):
        raise HTTPException(
            status_code=409,
            detail="Duplicate resume detected. This email or file has already been submitted.",
        )

    # ── Get job role ────────────────────────────────────────────────────────
    job = fs.get_job_role_by_id(job_role_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job role not found.")

    required_skills   = job.get("required_skills", [])
    min_threshold     = job.get("min_score_threshold", 60.0)
    job_role_name     = job.get("role_name", "Unknown")

    # ── Extract text ────────────────────────────────────────────────────────
    extraction = extract_resume_text(file_bytes)
    text       = extraction["text"]

    if not text.strip():
        raise HTTPException(status_code=422, detail="Could not extract text from resume.")

    # ── Detect skills ───────────────────────────────────────────────────────
    skill_data     = extract_skills(text)
    detected       = skill_data["detected_skills"]
    by_category    = skill_data["by_category"]

    # ── Match & score ───────────────────────────────────────────────────────
    match_result = match_skills(detected, required_skills, min_threshold)

    # ── Upload PDF to Firebase Storage ─────────────────────────────────────
    unique_name  = f"{uuid.uuid4().hex}_{resume.filename}"
    resume_url   = fs.upload_resume_to_storage(file_bytes, unique_name)

    # ── Save to database ────────────────────────────────────────────────────
    candidate_data = {
        "name":            name,
        "email":           email,
        "phone":           phone,
        "education":       education,
        "experience":      experience,
        "job_role_id":     job_role_id,
        "job_role":        job_role_name,
        "resume_url":      resume_url,
        "detected_skills": detected,
        "matched_skills":  match_result["matched_skills"],
        "missing_skills":  match_result["missing_skills"],
        "score":           match_result["score"],
        "file_hash":       file_hash,
        "skill_categories": by_category,
        "extraction_method": extraction["method"],
        "uid":             user["uid"],
    }
    candidate_id = fs.save_candidate(candidate_data)

    from models import SkillAnalysis
    analysis = SkillAnalysis(
        detected_skills  = detected,
        matched_skills   = match_result["matched_skills"],
        missing_skills   = match_result["missing_skills"],
        score            = match_result["score"],
        skill_categories = by_category,
    )

    return UploadResponse(
        success        = True,
        message        = f"Resume analyzed successfully. Score: {match_result['score']}%",
        candidate_id   = candidate_id,
        analysis       = analysis,
        candidate_name = name,
        score          = match_result["score"],
    )
