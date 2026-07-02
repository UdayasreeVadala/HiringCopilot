from typing import List, Dict, Any, Tuple
from backend.schemas import CandidateDNA, CandidateInsights

def generate_explanations(
    dna: CandidateDNA,
    insights: CandidateInsights,
    semantic_fit: float,
    skill_fit: float,
    goal_fit: float,
    traditional_rank: int,
    ai_rank: int,
    must_have: List[str]
) -> Tuple[List[str], List[str]]:
    reasons = []
    risks = []
    
    # 1. Generate Pros (Reasons)
    if skill_fit > 0.80:
        reasons.append("✓ Strong technical match: aligns closely with required skill profile.")
        
    # Check individual verified skills
    for skill, v_score in insights.verified_skills.items():
        if v_score >= 85 and skill in must_have:
            reasons.append(f"✓ Verified {skill} expertise: supported by extensive projects/experience.")
            
    if insights.growth_score >= 80:
        reasons.append(f"✓ High growth trajectory: showing rapid career progression ({insights.trajectory}).")
        
    if insights.credibility_score >= 85:
        reasons.append("✓ Exceptional credibility: candidate claims are verified against project evidence.")
        
    if goal_fit >= 0.80:
        reasons.append("✓ Strong outcome alignment: candidate accomplishments directly map to job goals.")
        
    if insights.intent_score >= 80:
        reasons.append("✓ Active learning behavior: recent certifications and skill updates show high motivation.")
        
    if insights.hidden_gem_score >= 80 and (traditional_rank - ai_rank > 20):
        # Hidden gem explanation
        # Let's see what skills are adjacent
        missing_skills = [req for req in must_have if req.lower() not in {s.lower() for s in dna.skills.keys()}]
        if missing_skills:
            reasons.append(f"✓ Skill Adjacency: possesses strong adjacent capabilities for missing keyword '{missing_skills[0]}'.")
        else:
            reasons.append("✓ High potential profile: overlooked by keyword filters but has excellent growth metrics.")
            
    if len(reasons) == 0:
        reasons.append("✓ Balanced general profile matching standard requirements.")
        
    # 2. Generate Cons (Risks)
    if insights.job_hopping_risk >= 50:
        risks.append("⚠ Job Hopping Risk: frequent role changes with average tenure under 12 months.")
        
    if insights.skill_inflation_risk >= 40:
        risks.append("⚠ Skill Inflation Risk: several listed skills lack concrete evidence in projects or work history.")
        
    if insights.seniority_mismatch_risk >= 50:
        risks.append("⚠ Seniority Mismatch: claimed title level exceeds logical experience timeline.")
        
    if insights.resume_quality_score < 70:
        risks.append("⚠ Resume completeness issue: profile is missing key sections or descriptive detail.")
        
    # Check if senior role requested, but candidate lacks leadership persona
    is_senior_job = any(arch in ["Senior", "Staff", "Principal"] for arch in must_have) or "senior" in dna.raw_text.lower()
    leader_score = insights.archetype_scores.get("Leader", 0.0)
    if is_senior_job and leader_score < 15.0:
        risks.append("⚠ Limited leadership indicators: profile shows few mentoring or strategic management outcomes.")
        
    if len(risks) == 0:
        risks.append("✓ Low overall risk profile.")
        
    return reasons[:4], risks[:2]
