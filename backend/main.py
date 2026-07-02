import uuid
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any

import backend.database as db
from backend.pipeline import run_job_pipeline, start_batch_processing_pipeline
from backend.engines.matching_ranking import rank_candidates, calculate_benchmark_similarity

app = FastAPI(title="AI Hiring Intelligence Platform API")

# Enable CORS for frontend flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class JobCreate(BaseModel):
    title: str
    description: str

class RecruiterAction(BaseModel):
    status: str  # Accept, Review Later, Reject
    feedback: Optional[str] = None

class WeightsConfig(BaseModel):
    semantic_fit: float
    skill_fit: float
    credibility_fit: float
    growth_fit: float
    intent_fit: float
    goal_fit: float
    hidden_gem_fit: float
    diversity_enabled: bool = True

@app.post("/jobs")
def create_job(job: JobCreate):
    job_id = f"job_{uuid.uuid4().hex[:6]}"
    job_dna = run_job_pipeline(job_id, job.title, job.description)
    return {
        "job_id": job_id,
        "title": job.title,
        "description": job.description,
        "job_dna": job_dna.dict()
    }

@app.get("/jobs/{job_id}")
def get_job_details(job_id: str):
    job_details = db.get_job(job_id)
    if not job_details:
        raise HTTPException(status_code=404, detail="Job not found")
    return job_details

@app.post("/jobs/{job_id}/upload")
async def upload_resumes(job_id: str, file: UploadFile = File(...)):
    # Verify job exists
    job_data = db.get_job(job_id)
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
        
    # Read file content
    contents = await file.read()
    
    # Start async pipeline
    start_batch_processing_pipeline(job_id, contents)
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Bulk resume processing started in the background."
    }

@app.get("/jobs/{job_id}/status")
def get_processing_status(job_id: str):
    status = db.get_processing_status(job_id)
    if not status:
        return {"job_id": job_id, "status": "idle", "progress": 0, "total_resumes": 0}
    return status

@app.get("/jobs/{job_id}/candidates")
def get_candidates(
    job_id: str,
    skill: Optional[str] = None,
    location: Optional[str] = None,
    persona: Optional[str] = None,
    max_risk: Optional[int] = None,
    min_score: Optional[float] = None,
    benchmark_id: Optional[str] = None
):
    # Fetch candidates matching filter parameters
    candidates = db.search_candidates_db(
        job_id=job_id,
        skill_filter=skill,
        location_filter=location,
        persona_filter=persona,
        max_risk_score=max_risk,
        min_score=min_score
    )
    
    # Handle talent cloning (benchmark candidate similarity)
    if benchmark_id:
        # Find benchmark candidate profile
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM candidates WHERE id = ?", (benchmark_id,))
        b_row = cursor.fetchone()
        conn.close()
        
        if b_row:
            from backend.schemas import CandidateDNA
            import json
            b_dna = CandidateDNA(
                id=b_row["id"],
                name=b_row["name"],
                email=b_row["email"],
                phone=b_row["phone"],
                location=b_row["location"],
                education=json.loads(b_row["education"]),
                experience=json.loads(b_row["experience"]),
                skills=json.loads(b_row["skills"]),
                projects=json.loads(b_row["projects"]),
                certifications=json.loads(b_row["certifications"]),
                raw_text=b_row["raw_text"]
            )
            
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, raw_text FROM candidates WHERE job_id = ?",
                (job_id,)
            )
            candidate_raw_text = {row["id"]: row["raw_text"] for row in cursor.fetchall()}
            conn.close()

            # Compute similarity for all candidates against the benchmark profile.
            for cand in candidates:
                target_dna = CandidateDNA(
                    id=cand["candidate_id"],
                    name=cand["candidate_name"],
                    email=cand["email"],
                    phone=cand["phone"],
                    location=cand["location"],
                    education=cand["education"],
                    experience=cand["experience"],
                    skills=cand["skills"],
                    projects=cand["projects"],
                    certifications=cand["certifications"],
                    raw_text=candidate_raw_text.get(cand["candidate_id"], "")
                )
                sim = calculate_benchmark_similarity(b_dna, target_dna)
                cand["similarity_score"] = round(sim * 100, 1)
                
            # Re-sort candidates by similarity score descending
            candidates.sort(key=lambda x: x.get("similarity_score", 0.0), reverse=True)
            
    return candidates

@app.post("/jobs/{job_id}/benchmark")
def set_benchmark_candidate(job_id: str, benchmark_id: Optional[str] = None):
    # Retrieve job
    job = db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    db.update_job_benchmark(job_id, benchmark_id)
    return {"message": "Benchmark candidate updated successfully", "benchmark_id": benchmark_id}

@app.post("/candidates/{cand_id}/action")
def record_recruiter_action(cand_id: str, action: RecruiterAction):
    db.update_candidate_status(cand_id, action.status, action.feedback)
    return {
        "candidate_id": cand_id,
        "status": action.status,
        "feedback": action.feedback,
        "message": "Recruiter status and feedback logged to preference database."
    }

@app.post("/jobs/{job_id}/recompute_rankings")
def recompute_rankings(job_id: str, config: WeightsConfig):
    # Fetch all raw candidates for the job
    candidates = db.search_candidates_db(job_id=job_id)
    if not candidates:
        return []
        
    # Extract weights dict
    weights_dict = {
        "semantic_fit": config.semantic_fit,
        "skill_fit": config.skill_fit,
        "credibility_fit": config.credibility_fit,
        "growth_fit": config.growth_fit,
        "intent_fit": config.intent_fit,
        "goal_fit": config.goal_fit,
        "hidden_gem_fit": config.hidden_gem_fit
    }
    
    # Run re-ranking
    updated_candidates = rank_candidates(candidates, weights_dict, config.diversity_enabled)
    
    # Save back updated scores to rankings table
    for uc in updated_candidates:
        # Re-save each ranking to DB
        from backend.schemas import RankingResult
        import json
        
        # Load existing reason/risks from SQLite row mapping
        rank_res = RankingResult(
            candidate_id=uc["candidate_id"],
            candidate_name=uc["candidate_name"],
            persona=uc["persona"],
            semantic_fit=uc["semantic_fit"],
            skill_fit=uc["skill_fit"],
            goal_fit=uc["goal_fit"],
            credibility_fit=uc["credibility_fit"],
            growth_fit=uc["growth_fit"],
            intent_fit=uc["intent_fit"],
            hidden_gem_fit=uc["hidden_gem_fit"],
            final_score=uc["final_score"],
            success_probability=uc["success_probability"],
            readiness_score=uc["readiness_score"],
            traditional_rank=uc["traditional_rank"],
            ai_rank=uc["ai_rank"],
            reasons=uc["reasons"],
            risks=uc["risks"],
            status=uc["status"],
            feedback=uc.get("feedback")
        )
        db.save_ranking(rank_res, job_id)
        
    return updated_candidates
