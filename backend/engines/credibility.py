from typing import Dict, Tuple, List
from backend.schemas import CandidateDNA

def verify_candidate_claims(dna: CandidateDNA) -> Tuple[int, Dict[str, int]]:
    verified_skills = {}
    total_score = 0
    
    if not dna.skills:
        return 50, {}
        
    text_lower = dna.raw_text.lower()
    projects_text = " ".join([p.get("title", "") + " " + p.get("impact", "") for p in dna.projects]).lower()
    exp_text = " ".join([e.get("title", "") + " " + e.get("period", "") for e in dna.experience]).lower()
    cert_text = " ".join(dna.certifications).lower()
    
    for skill in dna.skills.keys():
        skill_lower = skill.lower()
        
        # Base verification: starts at 50 if it was parsed in the document
        v_score = 50
        
        # Check projects evidence
        if skill_lower in projects_text:
            v_score += 20
            
        # Check work experience evidence
        if skill_lower in exp_text:
            v_score += 20
            
        # Check certifications evidence
        if skill_lower in cert_text:
            v_score += 10
            
        # Proximity/Frequency check in the full raw text: if mentioned 3+ times, add boost
        if text_lower.count(skill_lower) >= 3:
            v_score += 10
            
        # Cap at 100
        v_score = min(100, v_score)
        verified_skills[skill] = v_score
        total_score += v_score
        
    avg_credibility = int(total_score / len(dna.skills))
    
    # Consistency check
    # If candidate claims senior/principal titles with very short work history
    total_exp_years = sum(exp.get("duration_years", 0.0) for exp in dna.experience)
    
    senior_titles = ["principal", "staff", "architect", "lead", "director", "manager", "head", "vp"]
    has_senior_title = any(any(title_kw in exp.get("title", "").lower() for title_kw in senior_titles) for exp in dna.experience)
    
    if has_senior_title and total_exp_years < 3.0:
        # Consistency mismatch flag
        avg_credibility = max(10, avg_credibility - 25)
        
    # Cap between 10 and 100
    avg_credibility = max(10, min(100, avg_credibility))
    
    return avg_credibility, verified_skills
