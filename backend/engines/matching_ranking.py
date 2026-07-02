import re
from typing import List, Dict, Any, Optional
from backend.schemas import JobDNA, CandidateDNA, CandidateInsights
from backend.engines.resume_intel import get_embedding_model, HAS_SENTENCE_TRANSFORMERS

try:
    import numpy as np
except ImportError:
    pass

DEFAULT_WEIGHTS = {
    "semantic_fit": 0.25,
    "skill_fit": 0.20,
    "credibility_fit": 0.15,
    "growth_fit": 0.15,
    "intent_fit": 0.10,
    "goal_fit": 0.10,
    "hidden_gem_fit": 0.05
}

def compute_cosine_similarity(vec1: Any, vec2: Any) -> float:
    dot = float(np.dot(vec1, vec2))
    norm1 = float(np.linalg.norm(vec1))
    norm2 = float(np.linalg.norm(vec2))
    if norm1 > 0 and norm2 > 0:
        return dot / (norm1 * norm2)
    return 0.0

def calculate_semantic_fit(job_desc: str, candidate_text: str) -> float:
    model = get_embedding_model()
    if not HAS_SENTENCE_TRANSFORMERS or model is None:
        # Fallback keyword match similarity
        j_words = set(re.findall(r'\w+', job_desc.lower()))
        c_words = set(re.findall(r'\w+', candidate_text.lower()))
        intersection = j_words.intersection(c_words)
        if not j_words or not c_words:
            return 0.5
        return len(intersection) / (len(j_words) ** 0.5 * len(c_words) ** 0.5)
        
    try:
        # Embed and compute similarity
        j_emb = model.encode(job_desc[:1000])
        c_emb = model.encode(candidate_text[:1000])
        sim = compute_cosine_similarity(j_emb, c_emb)
        # Scale to 0-1 range
        return float(max(0.0, min(1.0, (sim + 1) / 2)))
    except Exception:
        return 0.65

def calculate_skill_fit(cand_skills: List[str], must_have: List[str], nice_to_have: List[str]) -> float:
    if not must_have and not nice_to_have:
        return 1.0
        
    cand_skills_lower = {s.lower() for s in cand_skills}
    
    # Must have matches
    must_matches = sum(1 for s in must_have if s.lower() in cand_skills_lower)
    must_ratio = must_matches / len(must_have) if must_have else 1.0
    
    # Nice to have matches
    nice_matches = sum(1 for s in nice_to_have if s.lower() in cand_skills_lower)
    nice_ratio = nice_matches / len(nice_to_have) if nice_to_have else 1.0
    
    # Weight: 80% must have, 20% nice to have
    score = (must_ratio * 0.8) + (nice_ratio * 0.2)
    return float(max(0.0, min(1.0, score)))

def calculate_goal_fit(goals: List[str], candidate_projects: List[Dict[str, Any]]) -> float:
    # Outcome match: how well does the candidate's project work map to the business goals?
    if not goals or not candidate_projects:
        return 0.5
        
    model = get_embedding_model()
    if not HAS_SENTENCE_TRANSFORMERS or model is None:
        # Fallback simple keyword match
        proj_text = " ".join([p.get("impact", "") for p in candidate_projects]).lower()
        matches = sum(1 for g in goals if any(word in proj_text for word in g.lower().split() if len(word) > 3))
        return float(matches / len(goals))
        
    try:
        # Embed goals and project impacts
        goal_embs = [model.encode(g) for g in goals]
        proj_texts = [p.get("impact", "") for p in candidate_projects if p.get("impact")]
        if not proj_texts:
            return 0.5
            
        proj_embs = [model.encode(pt) for pt in proj_texts]
        
        # For each goal, find the maximum similarity with any candidate project impact
        total_similarity = 0.0
        for g_emb in goal_embs:
            max_sim = 0.0
            for p_emb in proj_embs:
                sim = compute_cosine_similarity(g_emb, p_emb)
                sim = (sim + 1) / 2 # normalize to 0-1
                if sim > max_sim:
                    max_sim = sim
            total_similarity += max_sim
            
        return float(total_similarity / len(goals))
    except Exception:
        return 0.60

def calculate_success_probability(
    goal_fit: float, 
    growth_score: int, 
    credibility_score: int, 
    avg_risk: float
) -> float:
    # SuccessProbability = (GoalMatch * 0.4) + (GrowthScore * 0.3) + (Credibility * 0.2) - (AverageRisk * 0.1)
    score = (goal_fit * 40.0) + (growth_score * 0.3) + (credibility_score * 0.2) - (avg_risk * 0.1)
    return float(max(5.0, min(99.0, score)))

def calculate_readiness_score(
    skill_fit: float,
    intent_score: int,
    credibility_score: int,
    avg_risk: float
) -> float:
    # HiringReadiness = SkillFit * 40 + Intent * 0.3 + Credibility * 0.3 - Risk * 0.1
    score = (skill_fit * 40.0) + (intent_score * 0.3) + (credibility_score * 0.3) - (avg_risk * 0.1)
    return float(max(5.0, min(99.0, score)))

def calculate_traditional_score(cand_skills: List[str], required_skills: List[str]) -> int:
    # Traditional ATS keyword count
    cand_skills_lower = {s.lower() for s in cand_skills}
    matches = sum(1 for s in required_skills if s.lower() in cand_skills_lower)
    return matches

def calculate_benchmark_similarity(benchmark_dna: CandidateDNA, candidate_dna: CandidateDNA) -> float:
    # Computes similarity of a candidate's resume to the benchmark candidate's resume
    model = get_embedding_model()
    if not HAS_SENTENCE_TRANSFORMERS or model is None:
        # Fallback to skills overlap
        s1 = set(benchmark_dna.skills.keys())
        s2 = set(candidate_dna.skills.keys())
        union = s1.union(s2)
        if not union:
            return 0.5
        return len(s1.intersection(s2)) / len(union)
        
    try:
        b_emb = model.encode(benchmark_dna.raw_text[:1000])
        c_emb = model.encode(candidate_dna.raw_text[:1000])
        sim = compute_cosine_similarity(b_emb, c_emb)
        return float(max(0.0, min(1.0, (sim + 1) / 2)))
    except Exception:
        return 0.5

def rank_candidates(
    candidates_list: List[Dict[str, Any]], 
    custom_weights: Optional[Dict[str, float]] = None,
    diversity_enabled: bool = True
) -> List[Dict[str, Any]]:
    
    weights = custom_weights if custom_weights else DEFAULT_WEIGHTS
    
    # Normalize weights just in case
    w_sum = sum(weights.values())
    if w_sum > 0:
        weights = {k: v / w_sum for k, v in weights.items()}
        
    scored_candidates = []
    
    for cand in candidates_list:
        semantic_fit = cand["semantic_fit"]
        skill_fit = cand["skill_fit"]
        goal_fit = cand["goal_fit"]
        credibility_fit = cand["credibility_score"] / 100.0
        growth_fit = cand["growth_score"] / 100.0
        intent_fit = cand["intent_score"] / 100.0
        hidden_gem_fit = cand["hidden_gem_score"] / 100.0
        
        final_score = (
            semantic_fit * weights.get("semantic_fit", 0.25) +
            skill_fit * weights.get("skill_fit", 0.20) +
            credibility_fit * weights.get("credibility_fit", 0.15) +
            growth_fit * weights.get("growth_fit", 0.15) +
            intent_fit * weights.get("intent_fit", 0.10) +
            goal_fit * weights.get("goal_fit", 0.10) +
            hidden_gem_fit * weights.get("hidden_gem_fit", 0.05)
        ) * 100.0
        
        cand_scored = dict(cand)
        cand_scored["final_score"] = round(final_score, 1)
        scored_candidates.append(cand_scored)
        
    # Sort by final score descending
    scored_candidates.sort(key=lambda x: x["final_score"], reverse=True)
    
    # Calculate traditional ranks based on skills match keyword intersection
    # and sort by traditional score
    trad_list = []
    for cand in scored_candidates:
        # Sum of matches of must_have skills
        trad_list.append((cand["candidate_id"], cand["skill_fit"]))
    # Sort by skills match
    trad_list.sort(key=lambda x: x[1], reverse=True)
    
    trad_ranks = {item[0]: idx + 1 for idx, item in enumerate(trad_list)}
    
    # Apply Shortlist Diversity Penalty to avoid homogenous shortlists
    if diversity_enabled:
        persona_counts = {}
        for idx, cand in enumerate(scored_candidates):
            persona = cand["persona"]
            # Count occurrences of this persona in higher ranks
            count = persona_counts.get(persona, 0)
            if count >= 3:
                # Deduct small percentage for homogenous penalty
                cand["final_score"] = round(cand["final_score"] * 0.95, 1)
            persona_counts[persona] = count + 1
        # Re-sort after diversity re-ranking
        scored_candidates.sort(key=lambda x: x["final_score"], reverse=True)
        
    # Set AI ranks and assign Traditional Ranks
    for idx, cand in enumerate(scored_candidates):
        cand["ai_rank"] = idx + 1
        cand["traditional_rank"] = trad_ranks[cand["candidate_id"]]
        
    return scored_candidates
