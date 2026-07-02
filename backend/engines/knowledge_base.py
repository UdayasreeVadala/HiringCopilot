from typing import Dict, Any, List

ROLE_KNOWLEDGE_BASE: Dict[str, Dict[str, Any]] = {
    "AI Product Engineer": {
        "must_have": ["Python", "RAG", "LLM", "Vector DB", "Embeddings"],
        "nice_to_have": ["AWS", "Docker", "Kubernetes", "FastAPI", "LangChain"],
        "goals": [
            "Deploy production AI systems",
            "Build enterprise search systems",
            "Optimize LLM latency and token usage"
        ],
        "hidden_intent": {
            "Production Engineering": 50.0,
            "LLM Development": 30.0,
            "Cloud Deployment": 20.0
        }
    },
    "AI Engineer": {
        "must_have": ["Python", "RAG", "LLM", "Transformers", "PyTorch"],
        "nice_to_have": ["LangChain", "Vector DB", "Fine-tuning", "Docker", "Git"],
        "goals": [
            "Implement state-of-the-art LLM pipelines",
            "Integrate retrieval-augmented generation systems",
            "Develop internal AI models and agents"
        ],
        "hidden_intent": {
            "LLM Development": 50.0,
            "Model Tuning": 30.0,
            "Production Engineering": 20.0
        }
    },
    "Data Scientist": {
        "must_have": ["Python", "SQL", "Pandas", "Scikit-Learn", "Machine Learning"],
        "nice_to_have": ["R", "Tableau", "AWS", "Jupyter", "PyTorch"],
        "goals": [
            "Build robust predictive models",
            "Analyze large customer behavior datasets",
            "Translate business questions into data-driven insights"
        ],
        "hidden_intent": {
            "Model Development": 50.0,
            "Data Analytics": 30.0,
            "Business Translation": 20.0
        }
    },
    "MLOps Engineer": {
        "must_have": ["Python", "Kubernetes", "Docker", "CI/CD", "AWS"],
        "nice_to_have": ["MLflow", "Kubeflow", "Terraform", "Monitoring", "Linux"],
        "goals": [
            "Automate model training and deployment pipelines",
            "Monitor production model reliability and performance",
            "Maintain scalable cloud infrastructure"
        ],
        "hidden_intent": {
            "Infrastructure Automation": 50.0,
            "Model Monitoring": 30.0,
            "Cloud Security": 20.0
        }
    },
    "Backend Engineer": {
        "must_have": ["Python", "SQL", "FastAPI", "PostgreSQL", "Database"],
        "nice_to_have": ["Redis", "Docker", "Celery", "AWS", "gRPC"],
        "goals": [
            "Design highly scalable database schemas",
            "Build robust APIs and server integrations",
            "Optimize backend system performance and query latency"
        ],
        "hidden_intent": {
            "API Design": 40.0,
            "Database Optimization": 30.0,
            "System Performance": 30.0
        }
    },
    "Research Scientist": {
        "must_have": ["Python", "PyTorch", "Transformers", "Deep Learning", "Algorithms"],
        "nice_to_have": ["LaTeX", "NumPy", "C++", "Jupyter", "Hugging Face"],
        "goals": [
            "Research and develop novel neural network models",
            "Publish findings in top AI/ML conferences (NeurIPS, ICML, CVPR)",
            "Run large-scale training simulations and compute management"
        ],
        "hidden_intent": {
            "Algorithmic Innovation": 60.0,
            "Academic Research": 30.0,
            "Performance Analysis": 10.0
        }
    }
}

def get_role_intent_base(role_title: str) -> Dict[str, Any]:
    # Try exact match or substring match
    for title, data in ROLE_KNOWLEDGE_BASE.items():
        if title.lower() in role_title.lower() or role_title.lower() in title.lower():
            return data
    # Return default generic profile if no match
    return {
        "must_have": ["Python", "SQL", "Git"],
        "nice_to_have": ["Docker", "AWS", "CI/CD"],
        "goals": ["Build efficient code structures", "Collaborate with cross-functional teams"],
        "hidden_intent": {"Software Engineering": 60.0, "Collaborative Projects": 40.0}
    }
