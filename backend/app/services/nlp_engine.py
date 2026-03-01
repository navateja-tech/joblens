import re
import unicodedata
from typing import List, Dict, Any, Set

from app.core.logging_config import logger

# ─────────────────────────────────────────────
# Skill Dictionary
# ─────────────────────────────────────────────

PROGRAMMING_LANGUAGES: Set[str] = {
    "python", "javascript", "typescript", "java", "go", "golang", "rust", "c++", "c#",
    "ruby", "scala", "kotlin", "swift", "php", "r", "matlab", "julia", "perl",
    "haskell", "elixir", "erlang", "dart", "bash", "shell", "powershell",
}

WEB_FRAMEWORKS: Set[str] = {
    "react", "reactjs", "react.js", "next.js", "nextjs", "vue", "vue.js", "vuejs",
    "angular", "angularjs", "svelte", "nuxt", "remix", "astro",
    "fastapi", "flask", "django", "express", "expressjs", "node.js", "nodejs",
    "spring", "spring boot", "nestjs", "rails", "ruby on rails", "laravel",
    "fastify", "hapi", "koa",
}

DATABASES: Set[str] = {
    "postgresql", "postgres", "mysql", "sqlite", "mongodb", "mongo", "redis",
    "elasticsearch", "cassandra", "dynamodb", "bigquery", "snowflake", "redshift",
    "oracle", "mssql", "sql server", "neo4j", "influxdb", "clickhouse",
}

CLOUD_DEVOPS: Set[str] = {
    "aws", "gcp", "azure", "docker", "kubernetes", "k8s", "terraform", "ansible",
    "jenkins", "github actions", "gitlab ci", "circleci", "argocd", "helm",
    "prometheus", "grafana", "datadog", "newrelic", "nginx", "apache",
    "linux", "ubuntu", "debian", "centos",
}

DATA_ML: Set[str] = {
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
    "pandas", "numpy", "spark", "hadoop", "kafka", "airflow",
    "mlflow", "kubeflow", "huggingface", "langchain", "faiss",
    "tableau", "power bi", "looker", "dbt",
}

TOOLS_PRACTICES: Set[str] = {
    "git", "github", "gitlab", "bitbucket", "jira", "confluence", "notion",
    "agile", "scrum", "kanban", "ci/cd", "tdd", "bdd", "microservices",
    "rest", "restful", "graphql", "grpc", "websocket", "api", "oauth",
    "jwt", "ssl", "tls", "oauth2",
}

ALL_SKILLS: Set[str] = (
    PROGRAMMING_LANGUAGES
    | WEB_FRAMEWORKS
    | DATABASES
    | CLOUD_DEVOPS
    | DATA_ML
    | TOOLS_PRACTICES
)

# Keywords strongly associated with "must-have"
MUST_HAVE_SIGNALS = {
    r"\brequired\b", r"\bmust\b", r"\bessential\b", r"\bmandatory\b",
    r"\bstrong\b", r"\b\d\+\s*years?\b", r"\bproficien", r"\bexpert",
    r"\bminimum\b", r"\bat least\b",
}

EXPERIENCE_PATTERN = re.compile(
    r"(\d+)\+?\s*(?:to\s*(\d+)\s*)?years?\s*(?:of\s+)?(?:experience|exp)",
    re.IGNORECASE,
)


def _clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"\s+", " ", text)
    return text.lower().strip()


def _extract_skills(text: str) -> List[str]:
    """Find skill mentions in text."""
    found = []
    for skill in sorted(ALL_SKILLS, key=len, reverse=True):  # longer skills first
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)
    return found


def _classify_skills(text: str, all_found_skills: List[str]) -> Dict[str, List[str]]:
    """Split found skills into must-have and good-to-have."""
    sentences = re.split(r"[.\n;]", text)
    must_have_in_context = set()

    for sentence in sentences:
        lower_s = sentence.lower()
        is_required = any(re.search(sig, lower_s) for sig in MUST_HAVE_SIGNALS)
        if is_required:
            for skill in all_found_skills:
                pattern = r"\b" + re.escape(skill) + r"\b"
                if re.search(pattern, lower_s, re.IGNORECASE):
                    must_have_in_context.add(skill)

    must_have = [s for s in all_found_skills if s in must_have_in_context]
    good_to_have = [s for s in all_found_skills if s not in must_have_in_context]

    # If classification is empty, split evenly
    if not must_have and all_found_skills:
        half = max(3, len(all_found_skills) // 2)
        must_have = all_found_skills[:half]
        good_to_have = all_found_skills[half:]

    return {"must_have": must_have[:12], "good_to_have": good_to_have[:10]}


def _extract_experience(text: str) -> str:
    match = EXPERIENCE_PATTERN.search(text)
    if match:
        low = match.group(1)
        high = match.group(2)
        if high:
            return f"{low}-{high} years"
        return f"{low}+ years"
    return ""


def _extract_tools(all_found: List[str]) -> List[str]:
    """Identify tool-category skills."""
    tool_skills = CLOUD_DEVOPS | TOOLS_PRACTICES | {"docker", "kubernetes", "git", "github", "gitlab"}
    return [s for s in all_found if s.lower() in {t.lower() for t in tool_skills}]


def _generate_suggestions(must_have: List[str], good_to_have: List[str], experience: str) -> List[str]:
    """Generate deep, contextual AI job analysis insights."""
    suggestions = []
    
    # 1. Experience & Seniority Insight
    if experience:
        if "1" in experience or "2" in experience and "10" not in experience:
            suggestions.append(f"🟢 **Entry/Mid-Level Focus**: Requires {experience}. Focus on highlighting your ability to learn quickly and your hands-on project execution.")
        elif "5" in experience or "7" in experience:
            suggestions.append(f"🟡 **Seniority Expected**: Requires {experience}. You must demonstrate leadership, architectural decisions, and cross-team collaboration, not just coding.")
        else:
            suggestions.append(f"🔵 **Experience Required**: {experience}. Tailor your resume to show career progression and sustained impact over time.")
            
    # 2. Core Tech Stack Insight
    if must_have:
        core = ", ".join(must_have[:3])
        suggestions.append(f"⚙️ **Core Stack Emphasis**: The foundation of this role rests heavily on **{core}**. Ensure your experience bullet points explicitly detail *how* you used these tools to solve problems, rather than just listing them.")
        
    # 3. Differentiator Insight
    if good_to_have:
        bonus = ", ".join(good_to_have[:2])
        suggestions.append(f"✨ **The Differentiator**: While many candidates will have the core skills, possessing **{bonus}** is marked as a strong plus. Moving these higher up in your resume will significantly boost your ATS ranking.")
        
    # 4. Actionable ATS Advice
    suggestions.append("🔍 **ATS Strategy**: Mirror the exact phrasing used in the job description for job titles and methodologies (e.g., if they say 'Agile/Scrum', use that exact string).")
    
    return suggestions


# ─────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────

def analyze_job_description(description: str) -> Dict[str, Any]:
    """
    Full NLP analysis of a job description.

    Returns structured JSON with skills, keywords, experience, suggestions.
    """
    if not description:
        return _empty_result()

    try:
        # Try to use spaCy + KeyBERT if available
        return _analyze_with_nlp(description)
    except Exception as e:
        logger.warning(f"Advanced NLP failed ({e}), using regex fallback")
        return _analyze_with_regex(description)


def _analyze_with_nlp(description: str) -> Dict[str, Any]:
    """Full NLP analysis using spaCy + KeyBERT."""
    import spacy
    from keybert import KeyBERT

    nlp = spacy.load("en_core_web_sm")
    kw_model = KeyBERT()

    clean = _clean_text(description)
    doc = nlp(description)

    # Skill extraction
    all_skills = _extract_skills(clean)
    classified = _classify_skills(clean, all_skills)
    tools = _extract_tools(all_skills)
    experience = _extract_experience(description)

    # KeyBERT top keywords
    try:
        keywords = kw_model.extract_keywords(
            description,
            keyphrase_ngram_range=(1, 2),
            stop_words="english",
            top_n=10,
        )
        top_keywords = [kw[0] for kw in keywords]
    except Exception:
        top_keywords = _fallback_keywords(clean)

    suggestions = _generate_suggestions(classified["must_have"], classified["good_to_have"], experience)

    return {
        "must_have_skills": classified["must_have"],
        "good_to_have_skills": classified["good_to_have"],
        "tools": tools[:8],
        "experience_required": experience,
        "top_keywords": top_keywords[:10],
        "resume_suggestions": suggestions,
    }


def _analyze_with_regex(description: str) -> Dict[str, Any]:
    """Regex-only fallback without heavy NLP models."""
    clean = _clean_text(description)
    all_skills = _extract_skills(clean)
    classified = _classify_skills(clean, all_skills)
    tools = _extract_tools(all_skills)
    experience = _extract_experience(description)
    top_keywords = _fallback_keywords(clean)
    suggestions = _generate_suggestions(classified["must_have"], classified["good_to_have"], experience)

    return {
        "must_have_skills": classified["must_have"],
        "good_to_have_skills": classified["good_to_have"],
        "tools": tools[:8],
        "experience_required": experience,
        "top_keywords": top_keywords[:10],
        "resume_suggestions": suggestions,
    }


def _fallback_keywords(clean_text: str) -> List[str]:
    """Extract frequent non-stopword tokens as keywords."""
    stopwords = {
        "the", "and", "or", "for", "with", "that", "this", "will", "have",
        "are", "you", "our", "your", "their", "from", "work", "team", "role",
        "about", "etc", "also", "such", "what", "when", "very", "more", "been",
        "they", "them", "but", "not", "can", "all", "any", "both", "each",
        "how", "its", "we", "to", "in", "of", "a", "an", "is", "be", "as",
        "at", "by", "do", "up", "use", "may", "new",
    }
    words = re.findall(r"\b[a-z]{3,}\b", clean_text)
    freq: Dict[str, int] = {}
    for w in words:
        if w not in stopwords:
            freq[w] = freq.get(w, 0) + 1

    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w for w, _ in sorted_words[:10]]


def _empty_result() -> Dict[str, Any]:
    return {
        "must_have_skills": [],
        "good_to_have_skills": [],
        "tools": [],
        "experience_required": "",
        "top_keywords": [],
        "resume_suggestions": ["Please provide a job description to analyze."],
    }
