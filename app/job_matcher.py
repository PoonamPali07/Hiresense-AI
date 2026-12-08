from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.nlp_processor import extract_skills

def calculate_text_similarity(resume_text, job_description):

    # Create TF-IDF vectorizer
    vectorizer = TfidfVectorizer()

    # Convert both documents into numerical vectors
    tfidf_matrix = vectorizer.fit_transform([
        resume_text,
        job_description
    ])

    # Calculate cosine similarity
    similarity = cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:2]
    )

    # Convert score into percentage
    score = similarity[0][0] * 100

    return round(score, 2)

def calculate_skill_match(resume_text, job_description):

    # Extract skills from resume
    resume_skills = set(extract_skills(resume_text))

    # Extract required skills from job description
    job_skills = set(extract_skills(job_description))

    # Find common skills
    matched_skills = resume_skills.intersection(job_skills)

    # Find missing skills
    missing_skills = job_skills - resume_skills

    # Calculate skill matching percentage
    if len(job_skills) == 0:
        skill_score = 0
    else:
        skill_score = (
            len(matched_skills) / len(job_skills)
        ) * 100

    return {
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "skill_score": round(skill_score, 2)
    }

def match_resume_to_job(resume_text, job_description):

    # Calculate text similarity
    text_score = calculate_text_similarity(
        resume_text,
        job_description
    )

    # Calculate skill matching
    skill_result = calculate_skill_match(
        resume_text,
        job_description
    )

    skill_score = skill_result["skill_score"]

    # Calculate overall score
    if not skill_result["matched_skills"] and not skill_result["missing_skills"]:
        overall_score = text_score
    else:
        overall_score = (
            (text_score * 0.40) +
            (skill_score * 0.60)
        )

    return {
        "text_similarity": text_score,
        "skill_score": skill_score,
        "overall_match": round(overall_score, 2),
        "matched_skills": skill_result["matched_skills"],
        "missing_skills": skill_result["missing_skills"]
    }
