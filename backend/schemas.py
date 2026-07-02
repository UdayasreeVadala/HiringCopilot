from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any

class JobDNA(BaseModel):
    role_archetypes: Dict[str, float] = Field(..., description="Archetype percentages")
    must_have: List[str]
    nice_to_have: List[str]
    goals: List[str]
    hidden_intent: Dict[str, float]

class CandidateDNA(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    location: str
    education: List[Dict[str, Any]]
    experience: List[Dict[str, Any]]
    skills: Dict[str, float]  # Name -> self-claimed or parsed confidence
    projects: List[Dict[str, Any]]
    certifications: List[str]
    raw_text: str

class CandidateInsights(BaseModel):
    resume_quality_score: int
    quality_issues: List[str]
    credibility_score: int
    verified_skills: Dict[str, int]  # Name -> verification confidence
    growth_score: int
    trajectory: str
    intent_score: int
    job_hopping_risk: int
    skill_inflation_risk: int
    seniority_mismatch_risk: int
    archetype_scores: Dict[str, float]
    persona: str  # e.g., "AI Product Builder"
    hidden_gem_score: int

class RankingResult(BaseModel):
    candidate_id: str
    candidate_name: str
    persona: str
    semantic_fit: float
    skill_fit: float
    goal_fit: float
    credibility_fit: float
    growth_fit: float
    intent_fit: float
    hidden_gem_fit: float
    final_score: float
    success_probability: float
    readiness_score: float
    traditional_rank: int
    ai_rank: int
    reasons: List[str]
    risks: List[str]
    status: str = "Pending"  # Recruiter action: Accept, Review Later, Reject
    feedback: Optional[str] = None
