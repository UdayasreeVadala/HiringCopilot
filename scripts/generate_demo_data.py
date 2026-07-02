import os
import zipfile
import io
import random
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor

# Predefined pools of names, skills, companies, schools, etc.
FIRST_NAMES = ["Amit", "Rahul", "Priya", "Neha", "Sanjay", "Vikram", "Jessica", "David", "Sarah", "Alex", "Emily", "Michael", "Arjun", "Karan", "Anjali", "Rohan", "John", "Emma", "Daniel", "Lisa"]
LAST_NAMES = ["Sharma", "Verma", "Patel", "Singh", "Gupta", "Smith", "Johnson", "Davis", "Miller", "Wilson", "Jones", "Brown", "Taylor", "Kumar", "Rao", "Joshi", "Das", "Nair", "Reddy", "Mehta"]
CITIES = ["San Francisco, CA", "Seattle, WA", "New York, NY", "Austin, TX", "Boston, MA", "Los Angeles, CA", "Chicago, IL", "Denver, CO", "Atlanta, GA", "Remote"]
SCHOOLS = ["Stanford University", "UC Berkeley", "MIT", "Carnegie Mellon University", "IIT Bombay", "IIT Delhi", "BITS Pilani", "University of Washington", "UT Austin", "Georgia Tech"]
COMPANIES = ["Google", "Meta", "Amazon", "Microsoft", "Apple", "Netflix", "OpenAI", "Anthropic", "Stripe", "Uber", "Airbnb", "Snowflake", "Databricks", "Scale AI"]

TECH_SKILLS = [
    "Python", "SQL", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "AWS", "GCP", "Azure",
    "RAG", "LLM", "Transformers", "PyTorch", "TensorFlow", "Scikit-Learn", "Pandas", "NumPy",
    "LangChain", "LlamaIndex", "Vector DB", "Embeddings", "Fine-tuning", "CI/CD", "Git",
    "Redis", "Celery", "Flask", "Django", "React", "TypeScript", "Node.js", "Java", "C++"
]

PROJECT_TEMPLATES = [
    {
        "title": "Enterprise Vector Search Engine",
        "impact": "Designed and deployed a vector search database integration using FAISS and sentence-transformers, reducing search latency by 45% and improving search semantic relevancy score from 65 to 88."
    },
    {
        "title": "RAG Document Parsing Pipeline",
        "impact": "Built a document indexing pipeline for PDF structures using LangChain and LlamaIndex. Extracted text from tables and generated vector embeddings saved in Qdrant."
    },
    {
        "title": "LLM Latency Optimization Framework",
        "impact": "Implemented semantic caching for OpenAI API responses using Redis, saving 35% in token costs and reducing average user response time from 3.2 seconds to 450 milliseconds."
    },
    {
        "title": "Distributed Backend Architecture Upgrade",
        "impact": "Refactored PostgreSQL database schemas and migrated microservices to FastAPI. Built asynchronous background worker pipelines using Celery and Redis to handle bulk ingestion."
    },
    {
        "title": "MLOps Training & Deployment Pipeline",
        "impact": "Orchestrated containerized training pipelines using Kubeflow and Docker. Deployed models to AWS EKS with Prometheus monitoring, achieving 99.9% uptime SLA."
    },
    {
        "title": "Deep Learning Recommendation Engine",
        "impact": "Trained custom multi-modal PyTorch models on user engagement datasets. Improved conversion rates by 12% across 2M daily active users."
    }
]

CERTIFICATIONS = [
    "AWS Certified Developer Associate",
    "AWS Certified Solutions Architect",
    "LangChain Developer Certification",
    "Google Cloud Professional Data Engineer",
    "TensorFlow Developer Certificate",
    "Scrum Alliance Certified ScrumMaster"
]

def generate_pdf_resume(filename: str, name: str, email: str, phone: str, location: str, education: list, experience: list, skills: list, projects: list, certs: list) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    story = []
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'NameTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=HexColor('#1E293B')
    )
    
    subtitle_style = ParagraphStyle(
        'ContactSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=HexColor('#64748B')
    )
    
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=HexColor('#0F172A'),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=HexColor('#334155'),
        spaceAfter=3
    )
    
    bullet_style = ParagraphStyle(
        'BulletTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=HexColor('#334155'),
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=2
    )
    
    # Header
    story.append(Paragraph(name, title_style))
    contact_line = f"{email} | {phone} | {location}"
    story.append(Paragraph(contact_line, subtitle_style))
    story.append(Spacer(1, 10))
    
    # Experience
    story.append(Paragraph("PROFESSIONAL EXPERIENCE", heading_style))
    for exp in experience:
        role_line = f"<b>{exp['title']}</b> | {exp['company']} ({exp['period']})"
        story.append(Paragraph(role_line, body_style))
        for bullet in exp['bullets']:
            story.append(Paragraph(f"• {bullet}", bullet_style))
        story.append(Spacer(1, 4))
        
    # Projects
    if projects:
        story.append(Paragraph("PROJECTS", heading_style))
        for proj in projects:
            story.append(Paragraph(f"<b>{proj['title']}</b>", body_style))
            story.append(Paragraph(f"• {proj['impact']}", bullet_style))
            story.append(Spacer(1, 4))
            
    # Education
    story.append(Paragraph("EDUCATION", heading_style))
    for edu in education:
        edu_line = f"{edu['degree']} in {edu['major']} - {edu['school']} ({edu['year']})"
        story.append(Paragraph(edu_line, body_style))
    story.append(Spacer(1, 4))
    
    # Skills
    story.append(Paragraph("TECHNICAL SKILLS", heading_style))
    skills_line = ", ".join(skills)
    story.append(Paragraph(skills_line, body_style))
    story.append(Spacer(1, 4))
    
    # Certifications
    if certs:
        story.append(Paragraph("CERTIFICATIONS", heading_style))
        for cert in certs:
            story.append(Paragraph(f"• {cert}", bullet_style))
            
    doc.build(story)
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data

def generate_mock_dataset(num_candidates: int = 100) -> bytes:
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for idx in range(num_candidates):
            name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            email = f"{name.lower().replace(' ', '.')}@example.com"
            phone = f"({random.randint(100, 999)}) {random.randint(100, 999)}-{random.randint(1000, 9999)}"
            location = random.choice(CITIES)
            
            # Education
            education = [{
                "degree": random.choice(["B.S.", "M.S.", "Ph.D."]),
                "major": random.choice(["Computer Science", "Data Science", "Electrical Engineering"]),
                "school": random.choice(SCHOOLS),
                "year": str(random.randint(2018, 2024))
            }]
            
            # Decide Candidate Category
            # 1: Perfect Fit, 2: Hidden Gem, 3: Job Hopper, 4: Seniority Mismatch / Skill Inflation, 5: Unrelated
            category_rand = random.random()
            
            experience = []
            skills = []
            projects = []
            certs = []
            
            if category_rand < 0.15:
                # 1. Perfect Fit (AWS, Python, RAG, LLMs, FastAPI, FastAPI, 5+ yrs)
                skills = ["Python", "RAG", "LLM", "Vector DB", "FastAPI", "AWS", "Docker", "Git", "SQL"]
                experience = [
                    {
                        "title": "Senior AI Product Engineer",
                        "company": random.choice(COMPANIES),
                        "period": "Jan 2023 - Present",
                        "bullets": [
                            "Built customer-facing generative AI search engines using LangChain, RAG, and Vector DB stores.",
                            "Optimized model latency by implementing Redis semantics caches for prompt outputs.",
                            "Mentored 3 junior software developers on vector database indexes and pipeline operations."
                        ]
                    },
                    {
                        "title": "Software Engineer",
                        "company": random.choice(COMPANIES),
                        "period": "May 2020 - Dec 2022",
                        "bullets": [
                            "Deployed containerized FastAPI backends on AWS using Docker and EC2.",
                            "Maintained database integrations with PostgreSQL and wrote complex SQL queries."
                        ]
                    }
                ]
                projects = [random.choice(PROJECT_TEMPLATES)]
                certs = [random.choice(CERTIFICATIONS)]
                
            elif category_rand < 0.35:
                # 2. Hidden Gem (No RAG/LLM in skills checklist, but has Vector Search, Embeddings, LangChain in projects/exp, 3+ yrs)
                skills = ["Python", "FastAPI", "Vector Search", "Embeddings", "Docker", "Git", "SQL", "PostgreSQL", "Pandas"]
                experience = [
                    {
                        "title": "Software Engineer II",
                        "company": random.choice(COMPANIES),
                        "period": "Jun 2022 - Present",
                        "bullets": [
                            "Integrated sentence embeddings similarity matching into search endpoints.",
                            "Optimized database indices using FAISS vector indexing to improve search queries."
                        ]
                    },
                    {
                        "title": "Junior Developer",
                        "company": random.choice(COMPANIES),
                        "period": "Jan 2020 - May 2022",
                        "bullets": [
                            "Assisted in backend REST API design using FastAPI and Docker containers.",
                            "Maintained SQL datasets and handled extraction transformations."
                        ]
                    }
                ]
                projects = [{
                    "title": "AI Semantic Clustering Project",
                    "impact": "Configured a LangChain agent mapping user resumes to cluster tags using cosine similarity, bypassing traditional keyword matching."
                }]
                certs = ["AWS Certified Developer Associate (2025)"]
                
            elif category_rand < 0.55:
                # 3. Job Hopper (Many short tenures under 1 year, good skills)
                skills = ["Python", "Docker", "Kubernetes", "AWS", "FastAPI", "Git", "SQL", "RAG"]
                experience = [
                    {
                        "title": "AI Developer",
                        "company": random.choice(COMPANIES),
                        "period": "Jul 2025 - Present",
                        "bullets": ["Wrote FastAPI microservices for vector databases."]
                    },
                    {
                        "title": "Software Engineer",
                        "company": random.choice(COMPANIES),
                        "period": "Aug 2024 - May 2025",
                        "bullets": ["Integrated RAG retrieval models."]
                    },
                    {
                        "title": "Backend Consultant",
                        "company": random.choice(COMPANIES),
                        "period": "Jan 2024 - Jul 2024",
                        "bullets": ["Wrote database triggers and query endpoints."]
                    },
                    {
                        "title": "Junior Developer",
                        "company": random.choice(COMPANIES),
                        "period": "Apr 2023 - Dec 2023",
                        "bullets": ["Maintained REST API servers and did deployments."]
                    }
                ]
                projects = [random.choice(PROJECT_TEMPLATES)]
                
            elif category_rand < 0.75:
                # 4. Seniority Mismatch / Skill Inflation (1-2 yrs experience, claims "Principal AI Architect" or lists RAG with 0 details)
                skills = ["Python", "RAG", "LLM", "Vector DB", "Docker", "Kubernetes", "AWS", "PyTorch", "TensorFlow", "Scikit-Learn"]
                experience = [
                    {
                        "title": "Principal AI Architect",
                        "company": "Startup Inc",
                        "period": "Mar 2025 - Present",
                        "bullets": [
                            "Responsible for overall company AI technology strategies and direction.",
                            "Led development of database storage architectures."
                        ]
                    },
                    {
                        "title": "Intern",
                        "company": random.choice(COMPANIES),
                        "period": "Jun 2024 - Aug 2024",
                        "bullets": ["Wrote scripts to clean dataset arrays in python."]
                    }
                ]
                projects = [{"title": "Quick Project", "impact": "Wrote a script."}]
                
            else:
                # 5. Unrelated / Poor Fit (e.g., Sales Manager, Customer Support, completely different skills)
                skills = ["Salesforce", "Customer Service", "Lead Generation", "Microsoft Excel", "Public Speaking", "Negotiation"]
                experience = [
                    {
                        "title": "Sales Account Executive",
                        "company": "Enterprise Sales Group",
                        "period": "Jan 2021 - Present",
                        "bullets": [
                            "Managed 40+ client pipelines, generating $1.2M in annual recurring revenue (ARR).",
                            "Conducted client product demo calls and handled customer onboarding support."
                        ]
                    },
                    {
                        "title": "Customer Support Representative",
                        "company": "Service First Corp",
                        "period": "Jun 2018 - Dec 2020",
                        "bullets": [
                            "Resolved user customer support tickets with a average resolution score of 95%."
                        ]
                    }
                ]
                
            # Build pdf
            filename = f"resume_{idx + 1}.pdf"
            pdf_data = generate_pdf_resume(
                filename=filename,
                name=name,
                email=email,
                phone=phone,
                location=location,
                education=education,
                experience=experience,
                skills=skills,
                projects=projects,
                certs=certs
            )
            zip_file.writestr(filename, pdf_data)
            
    return zip_buffer.getvalue()

def main():
    print("Generating mock candidates dataset...")
    zip_bytes = generate_mock_dataset(num_candidates=100)
    
    # Save candidates.zip in data directory
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    zip_path = os.path.join(data_dir, "candidates.zip")
    
    with open(zip_path, 'wb') as f:
        f.write(zip_bytes)
        
    print(f"Dataset generated and saved successfully to: {zip_path}")
    print(f"Generated 100 mock resumes in PDF format with diverse attributes.")

if __name__ == "__main__":
    main()
