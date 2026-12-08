
import re


def clean_text(text):

    # Convert text into lowercase
    text = text.lower()

    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text)

    # Remove unnecessary special characters
    text = re.sub(r'[^\w\s@.+#/-]', '', text)

    return text.strip()

# List of technical skills
SKILLS = [
    "python",
    "java",
    "javascript",
    "sql",
    "machine learning",
    "deep learning",
    "natural language processing",
    "fastapi",
    "django",
    "flask",
    "html",
    "css",
    "bootstrap",
    "react",
    "node.js",
    "mongodb",
    "mysql",
    "postgresql",
    "git",
    "github",
    "data analysis",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "excel"
]


# Skill synonyms
SKILL_ALIASES = {
    "ml": "machine learning",
    "js": "javascript",
    "nlp": "natural language processing"
}


def extract_skills(text):

    cleaned_text = clean_text(text)

    found_skills = []

    # Check every skill
    for skill in SKILLS:

        pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

        if re.search(pattern, cleaned_text):

            found_skills.append(skill)

    # Check skill abbreviations
    for alias, actual_skill in SKILL_ALIASES.items():

        pattern = r'(?<!\w)' + re.escape(alias) + r'(?!\w)'

        if re.search(pattern, cleaned_text):

            if actual_skill not in found_skills:
                found_skills.append(actual_skill)

    return found_skills

def extract_email(text):

    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'

    emails = re.findall(email_pattern, text)

    return emails[0] if emails else None


def extract_phone(text):

    phone_pattern = r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)'

    phones = re.findall(phone_pattern, text)

    return phones[0] if phones else None

def analyze_resume(text):

    cleaned_text = clean_text(text)

    result = {
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(cleaned_text)
    }

    return result
