from typing import List, Dict, Set
from backend.schemas import CandidateDNA

# Adjacency maps for tech skills
SKILL_ADJACENCY_MAP: Dict[str, List[str]] = {
    "RAG": ["embeddings", "vector db", "faiss", "retrieval", "langchain", "llamaindex", "chromadb", "milvus", "qdrant"],
    "LLM": ["transformers", "pytorch", "prompt engineering", "hugging face", "gpt", "fine-tuning", "bert", "deep learning"],
    "Kubernetes": ["docker", "devops", "aws", "gcp", "terraform", "monitoring", "ansible", "ci/cd"],
    "FastAPI": ["flask", "django", "python", "api", "rest", "backend", "graphene", "graphql"],
    "PyTorch": ["tensorflow", "deep learning", "neural network", "machine learning", "numpy", "keras", "jax"],
    "Scikit-Learn": ["pandas", "numpy", "statistics", "data science", "regression", "machine learning", "matplotlib", "seaborn"],
    "MLOps": ["docker", "kubernetes", "mlflow", "kubeflow", "ci/cd", "monitoring", "jenkins", "gitops"],
    "Vector DB": ["faiss", "chromadb", "qdrant", "milvus", "elasticsearch", "pinecone"],
    "Embeddings": ["word2vec", "bert", "transformers", "sentence similarity", "encoder"],
    "AWS": ["gcp", "azure", "cloud", "ec2", "s3", "rds", "lambda", "iam"]
}

def calculate_skill_adjacency(candidate_skills: List[str], required_skills: List[str]) -> float:
    if not required_skills:
        return 100.0
        
    cand_skills_lower = {s.lower() for s in candidate_skills}
    missing_required = [req for req in required_skills if req.lower() not in cand_skills_lower]
    
    if not missing_required:
        # Candidate has all required skills
        return 100.0
        
    total_adj_score = 0.0
    for req in missing_required:
        req_key = req
        # Find match in map (case-insensitive keys)
        adj_keywords = []
        for k, v in SKILL_ADJACENCY_MAP.items():
            if k.lower() == req.lower():
                adj_keywords = v
                break
                
        if not adj_keywords:
            continue
            
        # Count how many of these adjacent keywords the candidate possesses
        matches = sum(1 for kw in adj_keywords if kw.lower() in cand_skills_lower)
        if matches == 1:
            total_adj_score += 60.0
        elif matches == 2:
            total_adj_score += 85.0
        elif matches >= 3:
            total_adj_score += 95.0
            
    # Calculate average adjacency for missing skills
    avg_adj = total_adj_score / len(missing_required)
    
    # Scale: if they have many missing skills but no adjacent skills, it will be 0.
    return round(avg_adj, 2)

def compute_hidden_gem_score(
    candidate_dna: CandidateDNA,
    required_skills: List[str],
    growth_score: int,
    credibility_score: int,
    intent_score: int
) -> int:
    cand_skills_list = list(candidate_dna.skills.keys())
    
    # Calculate skill adjacency
    adjacency = calculate_skill_adjacency(cand_skills_list, required_skills)
    
    # We penalize candidates who are already 100% exact keyword matches,
    # because a "Hidden Gem" is by definition someone traditional filters miss
    # (i.e. they are missing some exact keywords but have high potential).
    # If they match all keywords, their gem score is moderately high but not top.
    is_exact_match = all(req.lower() in {s.lower() for s in cand_skills_list} for req in required_skills)
    
    if is_exact_match:
        # They aren't "hidden" gems; they are obvious fits.
        # Give them a baseline adjacency of 50 for the hidden gem calculation
        adjacency = 50.0
        
    # Hidden Gem Formula:
    # HiddenGem = 0.4 * Adjacency + 0.3 * GrowthScore + 0.2 * Credibility + 0.1 * Intent
    gem_score = (0.4 * adjacency) + (0.3 * growth_score) + (0.2 * credibility_score) + (0.1 * intent_score)
    
    return int(max(10, min(100, gem_score)))
