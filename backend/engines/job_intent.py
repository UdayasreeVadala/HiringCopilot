import re
from typing import List, Dict, Tuple, Any
from backend.schemas import JobDNA
from backend.engines.knowledge_base import get_role_intent_base

COMMON_TECH_SKILLS = [
    "Python", "SQL", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "AWS", "GCP", "Azure",
    "RAG", "LLM", "Transformers", "PyTorch", "TensorFlow", "Scikit-Learn", "Pandas", "NumPy",
    "LangChain", "LlamaIndex", "Vector DB", "Embeddings", "Fine-tuning", "CI/CD", "Git",
    "Redis", "Celery", "Flask", "Django", "React", "TypeScript", "Node.js", "Java", "C++",
    "Spark", "Hadoop", "Tableau", "MLflow", "Kubeflow", "Terraform"
]

ARCHETYPE_KEYWORDS = {
    "AI Product Engineer": ["product", "customer", "rag", "vector db", "embeddings", "langchain", "llamaindex", "frontend", "fullstack", "ui", "streamlit", "fastapi"],
    "AI Engineer": ["llm", "transformers", "pytorch", "deep learning", "neural network", "rag", "fine-tuning", "model", "nlp"],
    "MLOps Engineer": ["kubernetes", "docker", "ci/cd", "deployment", "mlflow", "kubeflow", "monitoring", "pipeline", "infrastructure", "terraform", "aws", "gcp"],
    "Data Scientist": ["data science", "statistics", "pandas", "scikit-learn", "regression", "analytics", "sql", "visualization", "tableau", "model development"],
    "Backend Engineer": ["api", "database", "postgres", "sql", "redis", "celery", "django", "flask", "fastapi", "microservices", "scalable", "architecture"],
    "Research Scientist": ["research", "publication", "paper", "novel", "algorithmic", "pytorch", "theory", "thesis", "phd", "academic", "neurips", "icml"]
}

SENIORITY_KEYWORDS = {
    "Principal": ["principal", "distinguished", "10+ years", "12+ years"],
    "Staff": ["staff", "architect", "8+ years", "director"],
    "Senior": ["senior", "sr.", "5+ years", "6+ years", "lead"],
    "Mid": ["mid", "3+ years", "4+ years", "experienced"],
    "Junior": ["junior", "jr.", "1+ years", "2+ years", "entry-level"],
    "Intern": ["intern", "co-op", "student", "currently pursuing"]
}

def clean_text(text: str) -> str:
    return re.sub(r'\s+', ' ', text).strip()

def detect_seniority(text: str) -> str:
    text_lower = text.lower()
    for level, keywords in SENIORITY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                return level
    # Default to Mid if not specified
    return "Mid"

def extract_skills_from_jd(text: str) -> Tuple[List[str], List[str]]:
    # Split text into sentences
    sentences = re.split(r'[.!?\n]', text)
    must_haves = []
    nice_to_haves = []
    
    must_indicators = ["must have", "required", "mandatory", "essential", "minimum", "should have", "need"]
    nice_indicators = ["nice to have", "plus", "preferred", "optional", "bonus", "experience with", "desired", "beneficial"]
    
    for sentence in sentences:
        sentence_clean = clean_text(sentence)
        if not sentence_clean:
            continue
        
        # Check sentence content
        sentence_lower = sentence_clean.lower()
        
        # Extract matches from COMMON_TECH_SKILLS
        matched_skills = []
        for skill in COMMON_TECH_SKILLS:
            # Word boundary check for skill (avoid matching "R" inside words, etc.)
            pattern = rf"\b{re.escape(skill.lower())}\b"
            # Special case for C++ and .net
            if skill.lower() == "c++":
                pattern = r"\bc\+\+\b"
            
            if re.search(pattern, sentence_lower):
                matched_skills.append(skill)
                
        if matched_skills:
            is_must = any(ind in sentence_lower for ind in must_indicators)
            is_nice = any(ind in sentence_lower for ind in nice_indicators)
            
            if is_must:
                must_haves.extend(matched_skills)
            elif is_nice:
                nice_to_haves.extend(matched_skills)
            else:
                # Default heuristic: if sentence mentions skills and doesn't specify nice to have, check general tone
                # For default we list as must-haves
                must_haves.extend(matched_skills)
                
    # Deduplicate and clean up
    must_haves = list(set(must_haves))
    nice_to_haves = list(set(nice_to_haves))
    
    # If a skill is in both, put it only in must_have
    nice_to_haves = [s for s in nice_to_haves if s not in must_haves]
    
    return must_haves, nice_to_haves

def extract_goals(text: str) -> List[str]:
    # Extract outcomes and action sentences
    sentences = re.split(r'[.!?\n]', text)
    goals = []
    action_verbs = ["build", "deploy", "design", "develop", "optimize", "implement", "create", "scale", "architect", "lead", "maintain", "integrate"]
    
    for sentence in sentences:
        sentence_clean = clean_text(sentence)
        if len(sentence_clean) < 20 or len(sentence_clean) > 120:
            continue
        sentence_lower = sentence_clean.lower()
        if any(sentence_lower.startswith(verb) or f" to {verb}" in sentence_lower for verb in action_verbs):
            # Clean bullet points or symbols
            goal = re.sub(r'^[\-\*\•\d\.\s]+', '', sentence_clean)
            goals.append(goal)
            
    # Return unique goals up to 4
    unique_goals = []
    for g in goals:
        if g not in unique_goals:
            unique_goals.append(g)
    return unique_goals[:4]

def classify_role_archetypes(text: str) -> Dict[str, float]:
    text_lower = text.lower()
    counts = {}
    total = 0
    
    for archetype, keywords in ARCHETYPE_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            # count occurrences
            score += text_lower.count(keyword)
        counts[archetype] = score
        total += score
        
    if total == 0:
        # Default distribution if text has no keywords
        return {"AI Product Engineer": 50.0, "Backend Engineer": 50.0}
        
    # Calculate percentage representation
    distribution = {}
    for archetype, score in counts.items():
        percentage = round((score / total) * 100, 1)
        if percentage > 0:
            distribution[archetype] = percentage
            
    # Normalize to 100%
    dist_sum = sum(distribution.values())
    if dist_sum > 0:
        distribution = {k: round((v / dist_sum) * 100, 1) for k, v in distribution.items()}
        
    return distribution

def process_job_description(title: str, raw_jd: str) -> JobDNA:
    # 1. Classify role archetypes
    archetypes = classify_role_archetypes(title + " " + raw_jd)
    
    # 2. Extract Skills
    must_have, nice_to_have = extract_skills_from_jd(raw_jd)
    
    # 3. Extract Goals
    goals = extract_goals(raw_jd)
    
    # 4. Get KB templates based on main archetype
    main_archetype = max(archetypes, key=archetypes.get) if archetypes else "AI Product Engineer"
    kb_data = get_role_intent_base(title or main_archetype)
    
    # 5. Merge JD extracted details with Role Knowledge Base
    # Merge skills: if JD has 0 skills extracted, fill from KB
    if not must_have:
        must_have = kb_data["must_have"]
    if not nice_to_have:
        nice_to_have = kb_data["nice_to_have"]
        
    # Ensure must-have has standard baseline elements
    for skill in kb_data["must_have"][:2]:
        if skill not in must_have and skill not in nice_to_have:
            must_have.append(skill)
            
    # Merge goals
    if not goals:
        goals = kb_data["goals"]
    else:
        # Pad with KB goals if we extracted too few
        for g in kb_data["goals"]:
            if len(goals) < 3 and g not in goals:
                goals.append(g)
                
    # Calculate hidden intent weights based on archetype composition
    hidden_intent = {}
    # Combine knowledge base priorities based on the archetype percentages
    for arch, weight in archetypes.items():
        arch_kb = get_role_intent_base(arch)
        arch_hidden = arch_kb.get("hidden_intent", {})
        for priority, p_val in arch_hidden.items():
            hidden_intent[priority] = hidden_intent.get(priority, 0.0) + (p_val * (weight / 100.0))
            
    # Normalize hidden intent to sum to 100
    hi_sum = sum(hidden_intent.values())
    if hi_sum > 0:
        hidden_intent = {k: round((v / hi_sum) * 100, 1) for k, v in hidden_intent.items()}
    else:
        hidden_intent = {"System Engineering": 50.0, "Core Development": 50.0}
        
    return JobDNA(
        role_archetypes=archetypes,
        must_have=must_have,
        nice_to_have=nice_to_have,
        goals=goals,
        hidden_intent=hidden_intent
    )
