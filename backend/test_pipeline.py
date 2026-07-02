import sys
import os
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import backend.database as db
from backend.pipeline import run_job_pipeline, run_candidate_pipeline

def test_pipeline():
    print("Initializing Database...")
    db.init_db()
    
    # 1. Job Description sample
    title = "AI Product Engineer"
    raw_jd = """
    Role: AI Product Engineer
    We are looking for a Senior AI Product Engineer to build next-generation search systems.
    
    Requirements:
    - You must have Python development experience.
    - Required: RAG architectures, LLM pipelines, and Vector DB implementations.
    - Essential: Embeddings similarity search experience.
    - Nice to have: AWS, Docker, Kubernetes deployment tools.
    - Plus: FastAPI backend structures.
    
    Outcomes & Goals:
    - Deploy production AI systems scaling to enterprise scale.
    - Build enterprise search systems using retrieve-and-generate patterns.
    - Optimize LLM latency and API calls.
    """
    
    print("Running Job Intent Pipeline...")
    job_id = "test_job_1"
    job_dna = run_job_pipeline(job_id, title, raw_jd)
    
    print("Job DNA Created:")
    print(json.dumps(job_dna.dict(), indent=2))
    
    # 2. Candidate Resume sample (Designed as a Hidden Gem: missing "RAG" keyword, but has "Vector Search" and "Embeddings")
    cand_id = "cand_test_rahul"
    resume_text = """
    Rahul Sharma
    rahul.sharma@example.com | (555) 019-2834 | San Francisco, CA
    
    Professional Experience:
    Senior Software Engineer | Jan 2023 - Present
    - Architected and built vector search systems for database queries.
    - Integrated sentence embeddings with FAISS vector stores to improve search.
    - Maintained backend microservices using Python and FastAPI.
    
    Software Engineer | Jun 2021 - Dec 2022
    - Deployed production AI models for text parsing.
    - Utilized docker containers to orchestrate local development setups.
    
    Junior Developer | May 2020 - May 2021
    - Assisted in database management using SQL.
    - Documented APIs and wrote unit tests in Python.
    
    Projects:
    Enterprise Search Engine Optimization
    - Built customer-facing search dashboard using Python, Vector DB, and FastAPI.
    - Integrated embeddings mappings which improved query accuracy by 35%.
    
    Certifications:
    - AWS Certified Developer Associate (2025)
    - LangChain Developer Bootcamp Completion Certificate (2025)
    
    Skills:
    Python, FastAPI, Vector Search, Embeddings, Docker, SQL, Git, AWS
    """
    
    print("\nRunning Candidate Pipeline...")
    cand_dna, insights, rank_res = run_candidate_pipeline(cand_id, resume_text, job_id, job_dna)
    
    print("Candidate DNA:")
    print(json.dumps(cand_dna.dict(), indent=2))
    print("\nCandidate Insights:")
    print(json.dumps(insights.dict(), indent=2))
    print("\nCandidate Ranking Placeholder:")
    print(json.dumps(rank_res.dict(), indent=2))
    
    # Save candidate and link to job
    db.save_candidate_and_insights(cand_dna, insights)
    db.associate_candidate_to_job(cand_id, job_id)
    db.save_ranking(rank_res, job_id)
    
    print("\nDatabase state verification:")
    job = db.get_job(job_id)
    print(f"Fetched Job: {job['title']} with {len(job['must_have'])} must-have skills.")
    
    candidates = db.search_candidates_db(job_id)
    print(f"Fetched {len(candidates)} candidates in DB.")
    for c in candidates:
        print(f"Candidate: {c['candidate_name']} | Persona: {c['persona']} | Growth Score: {c['growth_score']}")
        
    print("\nPipeline test complete. SUCCESS!")

if __name__ == "__main__":
    test_pipeline()
