from typing import List, Tuple
from backend.schemas import CandidateDNA

def analyze_resume_quality(dna: CandidateDNA) -> Tuple[int, List[str]]:
    score = 100
    issues = []
    
    # 1. Contact Information check
    if dna.email == "No Email Provided":
        score -= 15
        issues.append("Missing email address")
    if dna.phone == "No Phone Provided":
        score -= 10
        issues.append("Missing phone number")
    if dna.location == "Remote" or not dna.location:
        # Not a penalty, but note it
        pass
        
    # 2. Education check
    if not dna.education:
        score -= 15
        issues.append("No education details listed")
        
    # 3. Experience check
    if not dna.experience:
        score -= 25
        issues.append("No work history found")
    else:
        # Check brief descriptions
        total_duration = sum(exp.get("duration_years", 0.0) for exp in dna.experience)
        if total_duration < 1.0:
            score -= 10
            issues.append("Very short overall work duration listed (<1 year)")
            
    # 4. Projects check
    if not dna.projects:
        score -= 15
        issues.append("No projects listed to demonstrate hands-on application")
    else:
        for i, proj in enumerate(dna.projects):
            if len(proj.get("impact", "")) < 30:
                score -= 5
                issues.append(f"Brief or missing description in project: '{proj.get('title')}'")
                break # only penalize once
                
    # 5. Skills list check
    if not dna.skills:
        score -= 20
        issues.append("No technical skills detected in the document")
    elif len(dna.skills) < 4:
        score -= 10
        issues.append("Very few technical skills listed (<4)")
        
    # 6. Formatting / Length check
    words_count = len(dna.raw_text.split())
    if words_count < 100:
        score -= 20
        issues.append("Resume content is extremely brief (<100 words)")
    elif words_count > 1500:
        # Too long is also an issue, but minor
        score -= 5
        issues.append("Resume text is overly verbose (>1500 words)")
        
    # Keep score bounded
    score = max(10, min(100, score))
    return score, issues
