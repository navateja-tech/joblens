import io
import re
import math
from typing import List, Dict, Any, Tuple

from app.core.logging_config import logger
from app.services.nlp_engine import ALL_SKILLS, _clean_text, _extract_skills


def _extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using pdfplumber."""
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        return "\n".join(pages)
    except ImportError:
        logger.warning("pdfplumber not installed; using PyMuPDF fallback")
    except Exception as e:
        logger.warning(f"pdfplumber failed: {e}")

    # PyMuPDF fallback
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        return text
    except Exception as e:
        logger.error(f"PDF extraction failed completely: {e}")
        return ""


def _embed(text: str) -> List[float]:
    """Generate sentence embeddings using SentenceTransformers."""
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer("all-MiniLM-L6-v2")
        embedding = model.encode(text, normalize_embeddings=True)
        return embedding.tolist()
    except Exception as e:
        logger.warning(f"SentenceTransformer failed: {e}")
        return []


def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Compute cosine similarity between two vectors."""
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    mag_a = math.sqrt(sum(a ** 2 for a in vec_a))
    mag_b = math.sqrt(sum(b ** 2 for b in vec_b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def _compute_skill_overlap_score(resume_skills: List[str], job_skills: List[str]) -> Tuple[float, List[str], List[str]]:
    """
    Compute a skill-overlap score and find matched/missing skills.
    Returns (score 0-1, matched_skills, missing_skills)
    """
    if not job_skills:
        return 0.8, resume_skills[:5], []

    resume_set = {s.lower() for s in resume_skills}
    job_set = {s.lower() for s in job_skills}

    matched = list(resume_set & job_set)
    missing = list(job_set - resume_set)

    score = len(matched) / len(job_set) if job_set else 0.0
    return score, matched, missing


def _generate_improvement_tips(
    match_score: int,
    missing_skills: List[str],
    matched_skills: List[str],
    suggested_keywords: List[str],
) -> List[str]:
    """Generate highly actionable, contextual tips for the candidate."""
    tips = []

    # 1. High-level Strategy based on Score
    if match_score >= 80:
        tips.append("🎯 **Strong Alignment**: Your resume is a very strong match. Focus your interview prep on detailing *how* you used these skills, rather than proving you have them.")
    elif match_score >= 60:
        tips.append("✅ **Solid Foundation**: You meet the core requirements. To guarantee an interview, explicitly connect your past projects to the missing skills listed above.")
    elif match_score >= 40:
        tips.append("⚠️ **Skill Gap Warning**: The ATS will likely flag your resume as a partial match. You need to heavily emphasize the 'Suggested Keywords' below in your summary section to compensate.")
    else:
        tips.append("📚 **Pivot Required**: You are missing fundamental requirements. Prioritize building a portfolio project using the missing skills before applying.")

    # 2. Targeted Missing Skill Advice
    if missing_skills:
        core_missing = missing_skills[0]
        tips.append(f"🔧 **Address the Gap**: You are missing **{core_missing}**. If you have any exposure to it, add it to your 'Skills' section immediately. If not, consider doing a weekend crash course and adding a small section highlighting your 'Current Learning'.")

    # 3. Keyword Optimization
    if suggested_keywords:
        tips.append(f"🔍 **Keyword Injection**: The ATS is explicitly parsing for **{suggested_keywords[0]}**. Do not just list it—ensure it appears naturally inside a bullet point describing a business outcome.")

    # 4. Format & Impact
    tips.append("📈 **Quantify Impact**: Instead of 'Responsible for managing database,' write 'Architected database solutions that decreased query latency by 30%'.")
    tips.append("✨ **Summary Alignment**: Rewrite your 2-sentence Professional Summary at the top to exactly mirror the job title of this posting.")

    return tips[:8]


def analyze_resume(file_bytes: bytes, job_description: str, job_skills: List[str]) -> Dict[str, Any]:
    """
    Analyze a resume PDF against a job description.

    Returns match_score, missing_skills, suggested_keywords, improvement_tips, matched_skills.
    """
    # Extract resume text
    resume_text = _extract_text_from_pdf(file_bytes)
    if not resume_text.strip():
        return {
            "match_score": 0,
            "missing_skills": list(job_skills),
            "suggested_keywords": [],
            "improvement_tips": ["Could not extract text from PDF. Please ensure it's not scanned/image-only."],
            "matched_skills": [],
        }

    resume_clean = _clean_text(resume_text)
    job_clean = _clean_text(job_description)

    # Extract skills from resume
    resume_skills = _extract_skills(resume_clean)

    # Skill overlap score
    skill_score, matched_skills, missing_skills = _compute_skill_overlap_score(resume_skills, job_skills)

    # Semantic similarity using embeddings
    semantic_score = 0.5  # default
    try:
        resume_vec = _embed(resume_text[:2000])  # limit for speed
        job_vec = _embed(job_description[:2000])
        semantic_score = _cosine_similarity(resume_vec, job_vec)
    except Exception as e:
        logger.warning(f"Embedding comparison failed: {e}")

    # Weighted final score
    raw_score = (skill_score * 0.6) + (semantic_score * 0.4)
    match_score = min(100, max(5, round(raw_score * 100)))

    # Suggest keywords from the job that aren't in the resume
    job_keywords_in_text = _extract_skills(job_clean)
    resume_keywords = set(resume_clean.split())
    suggested_keywords = [
        kw for kw in job_keywords_in_text
        if kw.lower() not in resume_clean and kw not in matched_skills
    ][:8]

    improvement_tips = _generate_improvement_tips(
        match_score, missing_skills[:6], matched_skills[:6], suggested_keywords[:5]
    )

    return {
        "match_score": match_score,
        "missing_skills": missing_skills[:8],
        "suggested_keywords": suggested_keywords,
        "improvement_tips": improvement_tips,
        "matched_skills": matched_skills[:8],
    }
