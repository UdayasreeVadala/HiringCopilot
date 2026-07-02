import re
from backend.schemas import CandidateDNA

def estimate_candidate_intent(dna: CandidateDNA) -> int:
    # Base intent score starts at 60
    intent = 60
    
    # 1. Evaluate tenure stability
    if dna.experience:
        total_years = sum(exp.get("duration_years", 0.0) for exp in dna.experience)
        num_jobs = len(dna.experience)
        avg_tenure = total_years / num_jobs if num_jobs > 0 else 0
        
        if 1.2 <= avg_tenure <= 3.0:
            # High intent: candidate is at that sweet spot where they are likely ready to step up
            intent += 15
        elif avg_tenure < 1.2:
            # Active mover, very high intent to switch
            intent += 10
        elif avg_tenure > 4.5:
            # Low intent: very comfortable in their current long-term role, harder to recruit
            intent -= 15
            
    # 2. Activity indicators
    # Certifications count
    if dna.certifications:
        intent += min(15, len(dna.certifications) * 5)
        
    # Learning behaviors in text (courses, bootcamps, self-learning)
    learning_keywords = ["bootcamp", "course", "self-taught", "nanodegree", "udemy", "coursera", "edx", "specialization", "learned"]
    text_lower = dna.raw_text.lower()
    if any(kw in text_lower for kw in learning_keywords):
        intent += 8
        
    # Recency of projects/experience (checking if years 2025 or 2026 are mentioned)
    # We are in 2026 based on metadata
    if re.search(r'\b(2025|2026|present|current)\b', text_lower):
        intent += 10
        
    # Keep between 10 and 100
    intent = max(10, min(100, intent))
    return intent
