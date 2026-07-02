from typing import Dict, Tuple
from backend.schemas import CandidateDNA

def evaluate_candidate_risks(dna: CandidateDNA, verified_skills: Dict[str, int]) -> Tuple[int, int, int]:
    # 1. Job Hopping Risk
    job_hopping_risk = 0
    if dna.experience:
        total_jobs = len(dna.experience)
        short_jobs = sum(1 for exp in dna.experience if exp.get("duration_years", 0.0) < 1.1)
        very_short_jobs = sum(1 for exp in dna.experience if exp.get("duration_years", 0.0) < 0.75)
        # Avoid penalizing interns or candidates with only 1 job
        if total_jobs > 1:
            job_hopping_risk = int((short_jobs / total_jobs) * 80 + (very_short_jobs / total_jobs) * 20)
            
    # 2. Skill Inflation Risk
    # Check skills with low verification scores (< 60 means listed in skills list but never in experience or projects)
    skill_inflation_risk = 0
    if verified_skills:
        unverified_count = sum(1 for score in verified_skills.values() if score < 60)
        total_skills = len(verified_skills)
        skill_inflation_risk = int((unverified_count / total_skills) * 100)
        
    # 3. Seniority Mismatch Risk
    seniority_mismatch_risk = 0
    total_exp_years = sum(exp.get("duration_years", 0.0) for exp in dna.experience)
    
    titles = [exp.get("title", "").lower() for exp in dna.experience]
    has_principal = any(any(kw in t for kw in ["principal", "staff", "director", "architect", "head", "vp"]) for t in titles)
    has_senior = any(any(kw in t for kw in ["senior", "sr.", "lead", "manager"]) for t in titles)
    has_junior = any(any(kw in t for kw in ["junior", "jr.", "intern", "associate"]) for t in titles)
    
    if has_principal and total_exp_years < 4.0:
        seniority_mismatch_risk = 90
    elif has_principal and total_exp_years < 6.0:
        seniority_mismatch_risk = 60
    elif has_principal and has_junior and total_exp_years < 8.0:
        seniority_mismatch_risk = 45
    elif has_senior and total_exp_years < 2.5:
        seniority_mismatch_risk = 80
    elif has_senior and total_exp_years < 4.0:
        seniority_mismatch_risk = 40
    elif total_exp_years > 8.0 and has_junior:
        # Overqualification / stagnation risk
        seniority_mismatch_risk = 30
        
    return job_hopping_risk, skill_inflation_risk, seniority_mismatch_risk
