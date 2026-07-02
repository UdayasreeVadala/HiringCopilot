import re
from typing import List, Dict, Tuple, Any, Optional
from backend.schemas import CandidateDNA
from backend.engines.job_intent import COMMON_TECH_SKILLS

# Attempt to import sentence_transformers
try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False

ARCHETYPE_DESCRIPTIONS = {
    "Builder": "Hands-on developer focused on shipping features, writing clean code, building applications, and rapid prototyping.",
    "Researcher": "Academic-leaning scientist publishing papers, working on novel ML/DL algorithms, research models, and mathematical formulations.",
    "Architect": "System designer modeling high-scalability backend infrastructure, distributed systems, database schemas, and microservices.",
    "Leader": "Mentors engineers, guides product strategy, manages teams, coordinates stakeholders, and defines technical roadmaps.",
    "Operator": "Maintains infrastructure, deploys models, configures CI/CD pipelines, MLOps, cloud orchestration, and platform stability."
}

# Pre-compiled regex patterns
EMAIL_REGEX = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
PHONE_REGEX = re.compile(r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b')
# Matches typical locations like "City, State" or "City, Country"
LOCATION_REGEX = re.compile(r'\b([A-Z][a-zA-Z\s]+,\s*[A-Z]{2,3}|[A-Z][a-zA-Z\s]+,\s*[A-Z][a-zA-Z\s]+)\b')
DATE_PATTERN = re.compile(r'\b(19\d{2}|20\d{2}|present|now)\b', re.IGNORECASE)
MONTH_INDEX = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

# Global model instance placeholder
_model_instance = None

def get_embedding_model():
    global _model_instance
    if HAS_SENTENCE_TRANSFORMERS and _model_instance is None:
        try:
            # Load lightweight BAAI/bge-small-en-v1.5 model
            _model_instance = SentenceTransformer("BAAI/bge-small-en-v1.5")
        except Exception:
            pass
    return _model_instance

def extract_basic_info(text: str) -> Tuple[str, str, str, str]:
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # 1. Email (extract early so we can use it as name fallback)
    email_match = EMAIL_REGEX.search(text)
    email = email_match.group(0) if email_match else "No Email Provided"
    
    # 2. Phone
    phone_match = PHONE_REGEX.search(text)
    phone = phone_match.group(0) if phone_match else "No Phone Provided"
    
    # 3. Location
    loc_match = LOCATION_REGEX.search(text)
    location = loc_match.group(0) if loc_match else "Remote"
    
    # 4. Name extraction — multi-strategy approach
    name = "Unknown Candidate"
    
    # Strategy A: Check the first few lines for a plausible name
    # A name line is short, contains no emails/phones/URLs, and is mostly alphabetic
    for line in lines[:5]:
        # Skip lines that are section headers, contact info, or too long
        if len(line) > 50:
            continue
        if EMAIL_REGEX.search(line) or PHONE_REGEX.search(line):
            continue
        if any(kw in line.lower() for kw in ['experience', 'education', 'skills', 'summary', 'objective', 'http', 'www', '|', 'resume', 'curriculum']):
            continue
        # Check that the line looks like a human name (mostly letters and spaces)
        alpha_ratio = sum(c.isalpha() or c.isspace() for c in line) / max(len(line), 1)
        if alpha_ratio > 0.8 and 2 < len(line) < 50:
            # This looks like a name
            name = line.strip()
            break
    
    # Strategy B: If still unknown, try to extract name from email
    if name == "Unknown Candidate" and email != "No Email Provided":
        local_part = email.split('@')[0]
        # Remove trailing digits
        local_part = re.sub(r'\d+$', '', local_part)
        # Split on dots, underscores, hyphens
        parts = re.split(r'[._\-]+', local_part)
        if parts and all(len(p) > 0 for p in parts):
            name = ' '.join(p.capitalize() for p in parts)
    
    return name, email, phone, location

def extract_education(text: str) -> List[Dict[str, Any]]:
    education = []
    edu_keywords = ["degree", "bachelor", "master", "phd", "b.s", "m.s", "b.tech", "m.tech", "university", "college", "gpa"]
    lines = text.split('\n')
    for i, line in enumerate(lines):
        line_lower = line.lower()
        if any(keyword in line_lower for keyword in edu_keywords) and len(line.strip()) < 100:
            # Try to grab adjacent lines for context (dates, major, school)
            details = line.strip()
            # Look for graduation year
            year_match = re.search(r'\b(20\d{2}|19\d{2})\b', line)
            year = year_match.group(0) if year_match else "Unknown Year"
            
            education.append({
                "degree_info": details,
                "year": year
            })
    return education[:3]

def parse_experience_dates(text: str) -> Tuple[float, List[Dict[str, Any]]]:
    # Extract work history blocks and calculate durations
    experience = []
    total_years = 0.0
    lines = text.split('\n')
    month_pattern = r'Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December'
    
    def month_number(value: Optional[str], default: int) -> int:
        if not value:
            return default
        return MONTH_INDEX.get(value.strip().lower(), default)
    
    def duration_from_dates(start_year: int, end_year: int, start_month: int = 1, end_month: int = 12) -> float:
        months = ((end_year - start_year) * 12) + (end_month - start_month) + 1
        return max(0.25, months / 12.0)
    
    def clean_title_from_line(line: str) -> str:
        title = re.split(r'\s+[|—-]\s+|\s+\bat\b\s+', line.strip(), maxsplit=1, flags=re.IGNORECASE)[0]
        title = re.sub(r'\([^)]*\)', '', title).strip(" -—|")
        return title if 2 < len(title) < 80 else "Software Engineer"
    
    # Format from generated/demo resumes: "Senior Engineer — Company (2 yrs)".
    tenure_regex = re.compile(
        r'^(?P<title>.+?)\s*(?:[—|-]|\bat\b|\|)\s*.+?\((?P<amount>\d+(?:\.\d+)?)\s*(?P<unit>yrs?|years?|mos?|months?)\)',
        re.IGNORECASE
    )
    for line in lines:
        match = tenure_regex.search(line.strip())
        if not match:
            continue
        amount = float(match.group("amount"))
        unit = match.group("unit").lower()
        duration = amount / 12.0 if unit.startswith(("mo", "month")) else amount
        duration = max(0.25, duration)
        total_years += duration
        experience.append({
            "title": clean_title_from_line(match.group("title")),
            "duration_years": round(duration, 2),
            "period": match.group(0)
        })
    
    if experience:
        total_years = min(30.0, total_years)
        return total_years, experience
    
    # Regex to find date ranges: e.g. "Jan 2018 - Present", "05/2015 to 08/2019", "2014-2016"
    range_regex = re.compile(
        rf'\b(?P<start_month>{month_pattern}|\d{{1,2}})?[-.\s/]?\b(?P<start_year>19\d{{2}}|20\d{{2}})\b\s*(?:-|to|until)\s*\b(?P<end_month>{month_pattern}|\d{{1,2}})?[-.\s/]?\b(?P<end_year>19\d{{2}}|20\d{{2}}|Present|Now|Current)\b',
        re.IGNORECASE
    )
    
    matches = list(range_regex.finditer(text))
    
    for match in matches:
        start_year = int(match.group("start_year"))
        start_month = month_number(match.group("start_month"), 1)
        end_val = match.group("end_year")
        
        if end_val.lower() in ["present", "now", "current"]:
            end_year = 2026 # set current year as 2026 based on metadata
            end_month = 7
        else:
            try:
                end_year = int(end_val)
                end_month = month_number(match.group("end_month"), 12)
            except ValueError:
                end_year = start_year + 1
                end_month = 12
                
        duration = duration_from_dates(start_year, end_year, start_month, end_month)
        total_years += duration
        
        # Grab surrounding lines to identify title
        match_start = match.start()
        # Find corresponding line index
        accumulated = 0
        title = "Software Engineer"
        for line in lines:
            accumulated += len(line) + 1
            if accumulated >= match_start:
                title_line = line.strip()
                # Clean up if line is too long
                if len(title_line) < 100 and len(title_line) > 5:
                    title = clean_title_from_line(title_line)
                break
                
        experience.append({
            "title": title,
            "duration_years": round(duration, 2),
            "period": match.group(0)
        })
        
    # Cap total years at 30
    total_years = min(30.0, total_years)
    # If no dates found but experience terms present, give default 1-2 years
    if total_years == 0.0 and any(kw in text.lower() for kw in ["experience", "work", "job", "employment"]):
        total_years = 2.0
        experience.append({"title": "Engineer", "duration_years": 2.0, "period": "N/A"})
        
    return total_years, experience

def extract_skills_confidence(text: str) -> Dict[str, float]:
    text_lower = text.lower()
    skills_confidence = {}
    
    # We search the resume for skills and determine confidence based on frequency
    # and contextual indicators like "expert", "senior", "advanced".
    for skill in COMMON_TECH_SKILLS:
        pattern = rf"\b{re.escape(skill.lower())}\b"
        if skill.lower() == "c++":
            pattern = r"\bc\+\+\b"
            
        occurrences = len(re.findall(pattern, text_lower))
        if occurrences > 0:
            # Baseline confidence: 0.70 for 1 occurrence, up to 0.95 for 3+ occurrences
            confidence = 0.70 + min(0.25, (occurrences - 1) * 0.125)
            
            # Check context
            context_match = re.search(rf"(?:expert|senior|lead|proficient|advanced|years\s+of)\s*(?:in|with)?\s*{re.escape(skill.lower())}", text_lower)
            if context_match:
                confidence = min(0.99, confidence + 0.10)
                
            skills_confidence[skill] = round(confidence, 2)
            
    return skills_confidence

def extract_projects(text: str) -> List[Dict[str, Any]]:
    # Simple parser to find bullet points under "Projects" or "Work Experience"
    projects = []
    lines = text.split('\n')
    project_idx = -1
    
    for idx, line in enumerate(lines):
        if any(term in line.lower() for term in ["projects", "personal projects", "key projects"]):
            project_idx = idx
            break
            
    if project_idx != -1:
        # Collect lines under projects
        curr_proj = None
        for idx in range(project_idx + 1, min(len(lines), project_idx + 25)):
            line = lines[idx].strip()
            if not line:
                continue
            if any(term in line.lower() for term in ["skills", "experience", "education", "certifications"]):
                # hit next section
                break
                
            # If line is short and doesn't start with bullet point, could be a project title
            if len(line) < 40 and not line.startswith(("-", "*", "•")):
                if curr_proj:
                    projects.append(curr_proj)
                curr_proj = {"title": line, "impact": ""}
            elif line.startswith(("-", "*", "•")) and curr_proj:
                curr_proj["impact"] += line.lstrip("-*• ").strip() + " "
                
        if curr_proj:
            projects.append(curr_proj)
            
    # Fallback if no projects section: parse lines starting with bullet points in general
    if not projects:
        bullets = [line.strip().lstrip("-*• ") for line in lines if line.strip().startswith(("-", "*", "•"))]
        for i, bullet in enumerate(bullets[:3]):
            projects.append({
                "title": f"Project #{i+1}",
                "impact": bullet
            })
            
    # Standardize
    for p in projects:
        p["title"] = p.get("title", "Project Execution").strip()
        p["impact"] = p.get("impact", "Collaborated on codebase delivery and module implementation.").strip()
        
    return projects[:4]

def extract_certifications(text: str) -> List[str]:
    certifications = []
    cert_keywords = ["certified", "certification", "certifications", "certificate", "aws certified", "google cloud certified", "scrum master", "coursera", "udemy"]
    lines = text.split('\n')
    for line in lines:
        line_lower = line.lower()
        if any(kw in line_lower for kw in cert_keywords) and len(line.strip()) < 80:
            certifications.append(line.strip().lstrip("-*• "))
    return list(set(certifications))[:4]

def calculate_growth_score(experience: List[Dict[str, Any]]) -> Tuple[int, str]:
    # Compute growth based on titles over time
    growth_score = 50
    trajectory = "Entry Level"
    
    if not experience:
        return growth_score, trajectory
        
    titles = [exp["title"].lower() for exp in experience]
    
    # Hierarchy check
    senior_count = sum(1 for t in titles if any(kw in t for kw in ["senior", "sr.", "lead", "principal", "staff", "manager", "director"]))
    mid_count = sum(1 for t in titles if any(kw in t for kw in ["mid", "engineer", "developer", "analyst"]) and not any(kw in t for kw in ["senior", "sr.", "junior", "intern"]))
    junior_count = sum(1 for t in titles if any(kw in t for kw in ["junior", "jr.", "intern", "associate"]))
    
    if junior_count > 0 and senior_count > 0:
        # High growth: started junior, reached senior
        growth_score = 90
        trajectory = "Junior -> Mid -> Senior"
    elif junior_count > 0 and mid_count > 0:
        growth_score = 75
        trajectory = "Junior -> Mid"
    elif mid_count > 0 and senior_count > 0:
        growth_score = 85
        trajectory = "Mid -> Senior"
    elif senior_count > 0:
        growth_score = 80
        trajectory = "Established Senior"
    elif mid_count > 0:
        growth_score = 65
        trajectory = "Stable Engineer"
    else:
        growth_score = 60
        trajectory = "Associate"
        
    # Cap growth score
    growth_score = min(100, max(10, growth_score))
    return growth_score, trajectory

def classify_archetypes_embeddings(text: str) -> Dict[str, float]:
    model = get_embedding_model()
    if not HAS_SENTENCE_TRANSFORMERS or model is None:
        # Fallback to keyword classification
        return fallback_archetype_classifier(text)
        
    try:
        # Compute embeddings for candidate text (first 1000 words to avoid truncation issues)
        cleaned_text = " ".join(text.split()[:1000])
        cand_emb = model.encode(cleaned_text, convert_to_numpy=True)
        
        scores = {}
        for arch, desc in ARCHETYPE_DESCRIPTIONS.items():
            arch_emb = model.encode(desc, convert_to_numpy=True)
            # cosine similarity
            similarity = np.dot(cand_emb, arch_emb) / (np.linalg.norm(cand_emb) * np.linalg.norm(arch_emb))
            # Shift and scale range to get better dispersion
            scores[arch] = max(0.01, float(similarity))
            
        # Normalize to 100%
        total = sum(scores.values())
        if total > 0:
            scores = {k: round((v / total) * 100, 1) for k, v in scores.items()}
        return scores
    except Exception:
        return fallback_archetype_classifier(text)

def fallback_archetype_classifier(text: str) -> Dict[str, float]:
    text_lower = text.lower()
    counts = {}
    total = 0
    from backend.engines.job_intent import ARCHETYPE_KEYWORDS
    
    for archetype, keywords in ARCHETYPE_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            score += text_lower.count(keyword)
        # Apply slight bias/smoothing to avoid 0s
        counts[archetype] = score + 0.1
        total += score + 0.1
        
    distribution = {}
    for archetype, score in counts.items():
        percentage = round((score / total) * 100, 1)
        distribution[archetype] = percentage
        
    return distribution

def generate_persona(archetypes: Dict[str, float]) -> str:
    # Identify top two archetypes
    sorted_archs = sorted(archetypes.items(), key=lambda x: x[1], reverse=True)
    top_arch = sorted_archs[0][0]
    sec_arch = sorted_archs[1][0] if len(sorted_archs) > 1 else None
    
    if top_arch == "Builder":
        if sec_arch == "Architect":
            return "Platform Builder & Architect"
        elif sec_arch == "Researcher":
            return "Applied AI Engineer"
        elif sec_arch == "Leader":
            return "Lead Product Engineer"
        return "Product Software Builder"
    elif top_arch == "Researcher":
        if sec_arch == "Builder":
            return "Applied AI Research Scientist"
        elif sec_arch == "Architect":
            return "Deep Learning Systems Researcher"
        return "AI Core Algorithms Researcher"
    elif top_arch == "Architect":
        if sec_arch == "Builder":
            return "High-Scalability Backend Architect"
        elif sec_arch == "Operator":
            return "Cloud Platforms & Infrastructure Architect"
        return "Systems Solutions Architect"
    elif top_arch == "Operator":
        if sec_arch == "Builder":
            return "Production DevOps/MLOps Engineer"
        elif sec_arch == "Architect":
            return "Site Reliability Architect"
        return "Operations Engineer"
    elif top_arch == "Leader":
        if sec_arch == "Builder":
            return "Engineering Lead / Architect"
        return "Technical Program Leader"
        
    return f"AI {top_arch}"

def parse_resume_to_dna(cand_id: str, text: str) -> CandidateDNA:
    name, email, phone, location = extract_basic_info(text)
    education = extract_education(text)
    total_years, experience = parse_experience_dates(text)
    skills = extract_skills_confidence(text)
    projects = extract_projects(text)
    certifications = extract_certifications(text)
    
    return CandidateDNA(
        id=cand_id,
        name=name,
        email=email,
        phone=phone,
        location=location,
        education=education,
        experience=experience,
        skills=skills,
        projects=projects,
        certifications=certifications,
        raw_text=text
    )
