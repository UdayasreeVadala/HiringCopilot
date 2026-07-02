import sqlite3
import json
import os
from typing import List, Dict, Optional, Any
from backend.schemas import JobDNA, CandidateDNA, CandidateInsights, RankingResult

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "hiring_platform.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Jobs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id TEXT PRIMARY KEY,
        title TEXT,
        description TEXT,
        role_archetypes TEXT,
        must_have TEXT,
        nice_to_have TEXT,
        goals TEXT,
        hidden_intent TEXT,
        benchmark_candidate_id TEXT
    )
    """)
    
    # Candidates Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidates (
        id TEXT PRIMARY KEY,
        job_id TEXT,
        name TEXT,
        email TEXT,
        phone TEXT,
        location TEXT,
        education TEXT,
        experience TEXT,
        skills TEXT,
        projects TEXT,
        certifications TEXT,
        raw_text TEXT,
        FOREIGN KEY (job_id) REFERENCES jobs (id) ON DELETE CASCADE
    )
    """)
    
    # Candidate Insights Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS insights (
        candidate_id TEXT PRIMARY KEY,
        resume_quality_score INTEGER,
        quality_issues TEXT,
        credibility_score INTEGER,
        verified_skills TEXT,
        growth_score INTEGER,
        trajectory TEXT,
        intent_score INTEGER,
        job_hopping_risk INTEGER,
        skill_inflation_risk INTEGER,
        seniority_mismatch_risk INTEGER,
        archetype_scores TEXT,
        persona TEXT,
        hidden_gem_score INTEGER,
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
    )
    """)
    
    # Rankings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rankings (
        candidate_id TEXT PRIMARY KEY,
        job_id TEXT,
        semantic_fit REAL,
        skill_fit REAL,
        goal_fit REAL,
        credibility_fit REAL,
        growth_fit REAL,
        intent_fit REAL,
        hidden_gem_fit REAL,
        final_score REAL,
        success_probability REAL,
        readiness_score REAL,
        traditional_rank INTEGER,
        ai_rank INTEGER,
        reasons TEXT,
        risks TEXT,
        status TEXT DEFAULT 'Pending',
        feedback TEXT,
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE,
        FOREIGN KEY (job_id) REFERENCES jobs (id) ON DELETE CASCADE
    )
    """)
    
    # Processing Jobs Queue Table (for async state tracking)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS processing_jobs (
        job_id TEXT PRIMARY KEY,
        status TEXT,
        progress INTEGER,
        total_resumes INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    conn.commit()
    conn.close()

def save_job(job_id: str, title: str, description: str, job_dna: JobDNA):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO jobs 
    (id, title, description, role_archetypes, must_have, nice_to_have, goals, hidden_intent)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        job_id,
        title,
        description,
        json.dumps(job_dna.role_archetypes),
        json.dumps(job_dna.must_have),
        json.dumps(job_dna.nice_to_have),
        json.dumps(job_dna.goals),
        json.dumps(job_dna.hidden_intent)
    ))
    conn.commit()
    conn.close()

def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "role_archetypes": json.loads(row["role_archetypes"]),
            "must_have": json.loads(row["must_have"]),
            "nice_to_have": json.loads(row["nice_to_have"]),
            "goals": json.loads(row["goals"]),
            "hidden_intent": json.loads(row["hidden_intent"]),
            "benchmark_candidate_id": row["benchmark_candidate_id"]
        }
    return None

def update_job_benchmark(job_id: str, benchmark_candidate_id: Optional[str]):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE jobs SET benchmark_candidate_id = ? WHERE id = ?", (benchmark_candidate_id, job_id))
    conn.commit()
    conn.close()

def save_candidate_and_insights(cand_dna: CandidateDNA, insights: CandidateInsights):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Insert Candidate DNA
    cursor.execute("""
    INSERT OR REPLACE INTO candidates 
    (id, job_id, name, email, phone, location, education, experience, skills, projects, certifications, raw_text)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        cand_dna.id,
        "job_placeholder", # will be linked during pipeline runs
        cand_dna.name,
        cand_dna.email,
        cand_dna.phone,
        cand_dna.location,
        json.dumps(cand_dna.education),
        json.dumps(cand_dna.experience),
        json.dumps(cand_dna.skills),
        json.dumps(cand_dna.projects),
        json.dumps(cand_dna.certifications),
        cand_dna.raw_text
    ))
    
    # Insert Insights
    cursor.execute("""
    INSERT OR REPLACE INTO insights 
    (candidate_id, resume_quality_score, quality_issues, credibility_score, verified_skills, growth_score, trajectory, 
     intent_score, job_hopping_risk, skill_inflation_risk, seniority_mismatch_risk, archetype_scores, persona, hidden_gem_score)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        cand_dna.id,
        insights.resume_quality_score,
        json.dumps(insights.quality_issues),
        insights.credibility_score,
        json.dumps(insights.verified_skills),
        insights.growth_score,
        insights.trajectory,
        insights.intent_score,
        insights.job_hopping_risk,
        insights.skill_inflation_risk,
        insights.seniority_mismatch_risk,
        json.dumps(insights.archetype_scores),
        insights.persona,
        insights.hidden_gem_score
    ))
    
    conn.commit()
    conn.close()

def associate_candidate_to_job(cand_id: str, job_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE candidates SET job_id = ? WHERE id = ?", (job_id, cand_id))
    conn.commit()
    conn.close()

def save_ranking(rank_res: RankingResult, job_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO rankings 
    (candidate_id, job_id, semantic_fit, skill_fit, goal_fit, credibility_fit, growth_fit, intent_fit, 
     hidden_gem_fit, final_score, success_probability, readiness_score, traditional_rank, ai_rank, reasons, risks, status, feedback)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        rank_res.candidate_id,
        job_id,
        rank_res.semantic_fit,
        rank_res.skill_fit,
        rank_res.goal_fit,
        rank_res.credibility_fit,
        rank_res.growth_fit,
        rank_res.intent_fit,
        rank_res.hidden_gem_fit,
        rank_res.final_score,
        rank_res.success_probability,
        rank_res.readiness_score,
        rank_res.traditional_rank,
        rank_res.ai_rank,
        json.dumps(rank_res.reasons),
        json.dumps(rank_res.risks),
        rank_res.status,
        rank_res.feedback
    ))
    conn.commit()
    conn.close()

def update_candidate_status(cand_id: str, status: str, feedback: Optional[str] = None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE rankings 
    SET status = ?, feedback = COALESCE(?, feedback)
    WHERE candidate_id = ?
    """, (status, feedback, cand_id))
    conn.commit()
    conn.close()

def update_processing_job(job_id: str, status: str, progress: int, total_resumes: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO processing_jobs (job_id, status, progress, total_resumes)
    VALUES (?, ?, ?, ?)
    """, (job_id, status, progress, total_resumes))
    conn.commit()
    conn.close()

def get_processing_status(job_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM processing_jobs WHERE job_id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "job_id": row["job_id"],
            "status": row["status"],
            "progress": row["progress"],
            "total_resumes": row["total_resumes"]
        }
    return None

def search_candidates_db(
    job_id: str, 
    skill_filter: Optional[str] = None, 
    location_filter: Optional[str] = None,
    persona_filter: Optional[str] = None, 
    max_risk_score: Optional[int] = None,
    min_score: Optional[float] = None
) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT c.*, i.*, r.*
        FROM candidates c
        JOIN insights i ON c.id = i.candidate_id
        JOIN rankings r ON c.id = r.candidate_id
        WHERE c.job_id = ?
    """
    params = [job_id]
    
    if skill_filter:
        # Check skill matches inside the JSON dict structure
        query += " AND LOWER(c.skills) LIKE ?"
        params.append(f"%{skill_filter.strip().lower()}%")
        
    if location_filter:
        query += " AND c.location LIKE ?"
        params.append(f"%{location_filter}%")
        
    if persona_filter:
        query += " AND i.persona = ?"
        params.append(persona_filter)
        
    if max_risk_score is not None:
        query += " AND ((i.job_hopping_risk + i.skill_inflation_risk + i.seniority_mismatch_risk) / 3.0) <= ?"
        params.append(max_risk_score)
        
    if min_score is not None:
        query += " AND r.final_score >= ?"
        params.append(min_score)
        
    query += " ORDER BY r.final_score DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for r in rows:
        results.append({
            "candidate_id": r["id"],
            "candidate_name": r["name"],
            "email": r["email"],
            "phone": r["phone"],
            "location": r["location"],
            "education": json.loads(r["education"]),
            "experience": json.loads(r["experience"]),
            "skills": json.loads(r["skills"]),
            "projects": json.loads(r["projects"]),
            "certifications": json.loads(r["certifications"]),
            
            "resume_quality_score": r["resume_quality_score"],
            "quality_issues": json.loads(r["quality_issues"]),
            "credibility_score": r["credibility_score"],
            "verified_skills": json.loads(r["verified_skills"]),
            "growth_score": r["growth_score"],
            "trajectory": r["trajectory"],
            "intent_score": r["intent_score"],
            "job_hopping_risk": r["job_hopping_risk"],
            "skill_inflation_risk": r["skill_inflation_risk"],
            "seniority_mismatch_risk": r["seniority_mismatch_risk"],
            "archetype_scores": json.loads(r["archetype_scores"]),
            "persona": r["persona"],
            "hidden_gem_score": r["hidden_gem_score"],
            
            "semantic_fit": r["semantic_fit"],
            "skill_fit": r["skill_fit"],
            "goal_fit": r["goal_fit"],
            "credibility_fit": r["credibility_fit"],
            "growth_fit": r["growth_fit"],
            "intent_fit": r["intent_fit"],
            "hidden_gem_fit": r["hidden_gem_fit"],
            "final_score": r["final_score"],
            "success_probability": r["success_probability"],
            "readiness_score": r["readiness_score"],
            "traditional_rank": r["traditional_rank"],
            "ai_rank": r["ai_rank"],
            "reasons": json.loads(r["reasons"]),
            "risks": json.loads(r["risks"]),
            "status": r["status"],
            "feedback": r["feedback"]
        })
    return results

init_db()
