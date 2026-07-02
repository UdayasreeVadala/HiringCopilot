import zipfile
import io
import uuid
import threading
from typing import List, Dict, Any, Tuple, Optional
import backend.database as db
from backend.schemas import JobDNA, CandidateDNA, CandidateInsights, RankingResult
from backend.utils.document_parser import extract_text_from_pdf

from backend.engines.job_intent import process_job_description
from backend.engines.resume_intel import parse_resume_to_dna, classify_archetypes_embeddings, generate_persona
from backend.engines.resume_quality import analyze_resume_quality
from backend.engines.credibility import verify_candidate_claims
from backend.engines.risk import evaluate_candidate_risks
from backend.engines.skill_graph import compute_hidden_gem_score
from backend.engines.candidate_intent import estimate_candidate_intent
from backend.engines.matching_ranking import (
    calculate_semantic_fit, calculate_skill_fit, calculate_goal_fit,
    calculate_success_probability, calculate_readiness_score, rank_candidates
)
from backend.engines.explainability import generate_explanations

def run_job_pipeline(job_id: str, title: str, description: str) -> JobDNA:
    job_dna = process_job_description(title, description)
    db.save_job(job_id, title, description, job_dna)
    return job_dna

def run_candidate_pipeline(
    cand_id: str, 
    text: str, 
    job_id: str, 
    job_dna: JobDNA
) -> Tuple[CandidateDNA, CandidateInsights, RankingResult]:
    
    # 1. Parse Resume to DNA
    cand_dna = parse_resume_to_dna(cand_id, text)
    
    # 2. Compute Resume Quality Scorer
    quality_score, quality_issues = analyze_resume_quality(cand_dna)
    
    # 3. Credibility Verification
    credibility_score, verified_skills = verify_candidate_claims(cand_dna)
    
    # 4. Risk analysis
    job_hopping, skill_inflation, seniority_mismatch = evaluate_candidate_risks(cand_dna, verified_skills)
    avg_risk = (job_hopping + skill_inflation + seniority_mismatch) / 3.0
    
    # 5. Archetypes & Persona classification
    archetypes = classify_archetypes_embeddings(text)
    persona = generate_persona(archetypes)
    
    # 6. Intent Scorer
    intent_score = estimate_candidate_intent(cand_dna)
    
    # 7. Growth & Progression Score
    from backend.engines.resume_intel import calculate_growth_score
    growth_score, trajectory = calculate_growth_score(cand_dna.experience)
    
    # 8. Skill Graph (Hidden Gem) Score
    hidden_gem_score = compute_hidden_gem_score(
        candidate_dna=cand_dna,
        required_skills=job_dna.must_have,
        growth_score=growth_score,
        credibility_score=credibility_score,
        intent_score=intent_score
    )
    
    # Create CandidateInsights
    insights = CandidateInsights(
        resume_quality_score=quality_score,
        quality_issues=quality_issues,
        credibility_score=credibility_score,
        verified_skills=verified_skills,
        growth_score=growth_score,
        trajectory=trajectory,
        intent_score=intent_score,
        job_hopping_risk=job_hopping,
        skill_inflation_risk=skill_inflation,
        seniority_mismatch_risk=seniority_mismatch,
        archetype_scores=archetypes,
        persona=persona,
        hidden_gem_score=hidden_gem_score
    )
    
    # 8. Compute fit scores (Matching)
    semantic_reference = " ".join(job_dna.must_have + job_dna.nice_to_have + job_dna.goals).strip()
    if not semantic_reference:
        semantic_reference = " ".join(job_dna.role_archetypes.keys()) or "candidate role fit"
    semantic_fit = calculate_semantic_fit(semantic_reference, text)
    skill_fit = calculate_skill_fit(list(cand_dna.skills.keys()), job_dna.must_have, job_dna.nice_to_have)
    goal_fit = calculate_goal_fit(job_dna.goals, cand_dna.projects)
    
    success_probability = calculate_success_probability(goal_fit, growth_score, credibility_score, avg_risk)
    readiness_score = calculate_readiness_score(skill_fit, intent_score, credibility_score, avg_risk)
    
    # RankingResult placeholder (ranks will be assigned in batch processing phase)
    rank_res = RankingResult(
        candidate_id=cand_id,
        candidate_name=cand_dna.name,
        persona=persona,
        semantic_fit=round(semantic_fit, 2),
        skill_fit=round(skill_fit, 2),
        goal_fit=round(goal_fit, 2),
        credibility_fit=round(credibility_score / 100.0, 2),
        growth_fit=round(growth_score / 100.0, 2),
        intent_fit=round(intent_score / 100.0, 2),
        hidden_gem_fit=round(hidden_gem_score / 100.0, 2),
        final_score=0.0,  # will be computed in rank_candidates
        success_probability=round(success_probability, 1),
        readiness_score=round(readiness_score, 1),
        traditional_rank=999,
        ai_rank=999,
        reasons=[],
        risks=[]
    )
    
    return cand_dna, insights, rank_res

def _process_zip_worker(job_id: str, zip_bytes: bytes):
    try:
        # Load job metadata
        job_data = db.get_job(job_id)
        if not job_data:
            db.update_processing_job(job_id, "failed", 0, 0)
            return
            
        job_dna = JobDNA(
            role_archetypes=job_data["role_archetypes"],
            must_have=job_data["must_have"],
            nice_to_have=job_data["nice_to_have"],
            goals=job_data["goals"],
            hidden_intent=job_data["hidden_intent"]
        )
        
        # Open ZIP
        z = zipfile.ZipFile(io.BytesIO(zip_bytes))
        file_list = [f for f in z.namelist() if f.lower().endswith(('.pdf', '.txt'))]
        total_files = len(file_list)
        
        if total_files == 0:
            db.update_processing_job(job_id, "completed", 100, 0)
            return
            
        db.update_processing_job(job_id, "processing", 0, total_files)
        
        candidates_runs = []
        
        for idx, filename in enumerate(file_list):
            try:
                pdf_bytes = z.read(filename)
                text = extract_text_from_pdf(pdf_bytes)
                
                # Generate unique candidate ID
                cand_id = f"cand_{uuid.uuid4().hex[:6]}"
                
                # Run single candidate pipeline
                cand_dna, insights, rank_res = run_candidate_pipeline(cand_id, text, job_id, job_dna)
                
                # Save details
                db.save_candidate_and_insights(cand_dna, insights)
                db.associate_candidate_to_job(cand_id, job_id)
                
                # We store candidates_runs to run re-ranking at the end
                cand_dict = rank_res.dict()
                cand_dict["growth_score"] = insights.growth_score
                cand_dict["credibility_score"] = insights.credibility_score
                cand_dict["intent_score"] = insights.intent_score
                cand_dict["hidden_gem_score"] = insights.hidden_gem_score
                cand_dict["raw_text"] = text
                cand_dict["skills_list"] = list(cand_dna.skills.keys())
                candidates_runs.append((cand_dna, insights, cand_dict))
                
            except Exception as e:
                # Log single candidate processing failure but proceed
                print(f"Failed processing candidate {filename}: {e}")
                
            # Update processing status progress
            progress = int(((idx + 1) / total_files) * 90) # leave last 10% for sorting and saving
            db.update_processing_job(job_id, "processing", progress, total_files)
            
        # Re-rank all candidates together and generate reasons / risks
        if candidates_runs:
            candidates_dicts = [item[2] for item in candidates_runs]
            ranked_candidates = rank_candidates(candidates_dicts, diversity_enabled=True)
            
            for rc in ranked_candidates:
                # Find matching original run to grab DNA and Insights
                matching_run = next(item for item in candidates_runs if item[0].id == rc["candidate_id"])
                cand_dna, insights, _ = matching_run
                
                # Generate explainable reasons/risks
                reasons, risks = generate_explanations(
                    dna=cand_dna,
                    insights=insights,
                    semantic_fit=rc["semantic_fit"],
                    skill_fit=rc["skill_fit"],
                    goal_fit=rc["goal_fit"],
                    traditional_rank=rc["traditional_rank"],
                    ai_rank=rc["ai_rank"],
                    must_have=job_dna.must_have
                )
                
                # Reconstruct RankingResult
                final_rank_res = RankingResult(
                    candidate_id=rc["candidate_id"],
                    candidate_name=rc["candidate_name"],
                    persona=rc["persona"],
                    semantic_fit=rc["semantic_fit"],
                    skill_fit=rc["skill_fit"],
                    goal_fit=rc["goal_fit"],
                    credibility_fit=rc["credibility_fit"],
                    growth_fit=rc["growth_fit"],
                    intent_fit=rc["intent_fit"],
                    hidden_gem_fit=rc["hidden_gem_fit"],
                    final_score=rc["final_score"],
                    success_probability=rc["success_probability"],
                    readiness_score=rc["readiness_score"],
                    traditional_rank=rc["traditional_rank"],
                    ai_rank=rc["ai_rank"],
                    reasons=reasons,
                    risks=risks
                )
                
                # Save ranking results
                db.save_ranking(final_rank_res, job_id)
                
        # Process complete
        db.update_processing_job(job_id, "completed", 100, total_files)
        
    except Exception as e:
        print(f"Error in batch pipeline: {e}")
        db.update_processing_job(job_id, "failed", 100, 0)

def start_batch_processing_pipeline(job_id: str, zip_bytes: bytes) -> str:
    # Run pipeline in a background thread to keep API non-blocking
    thread = threading.Thread(target=_process_zip_worker, args=(job_id, zip_bytes))
    thread.start()
    return job_id
