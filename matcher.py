import re
import nltk
import pdfplumber
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

# ---------- NLTK SETUP ----------
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download("stopwords")
stop_words = set(stopwords.words("english"))

# ---------- SKILL CATEGORIES ----------
skill_categories = {
    "programming": ["python", "java", "c++", "golang"],
    "data": ["sql", "excel", "power bi", "statistics", "data analysis"],
    "ml_ai": ["machine learning", "deep learning", "nlp", "tensorflow", "opencv"],
    "cloud": ["aws", "azure", "gcp"]
}

# ---------- FILE READING ----------
def read_file_content(file_path):
    """Combines PDF and Text reading logic."""
    if file_path.endswith(".pdf"):
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    else:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

# ---------- CLEAN TEXT ----------
def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return " ".join(words)

# ---------- SCORING ----------
def tfidf_score(resume, job):
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_df=0.85)
    vectors = vectorizer.fit_transform([resume, job])
    score = cosine_similarity(vectors[0], vectors[1])[0][0]
    return round(score * 100, 2)

def keyword_overlap_score(resume, job):
    r_words = set(resume.split())
    j_words = set(job.split())
    if not j_words:
        return 0.0
    overlap = r_words.intersection(j_words)
    return round(len(overlap) / len(j_words) * 100, 2)

# ---------- SKILLS LOGIC ----------
def load_skills():
    file_path = "data/skills.txt"
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return [line.strip().lower() for line in f if line.strip()]
    # Fallback if skills.txt is missing
    return [skill for sublist in skill_categories.values() for skill in sublist]

def find_missing_skills(resume, job, skills):
    job_skills = {s for s in skills if s in job}
    resume_skills = {s for s in skills if s in resume}
    return sorted(job_skills - resume_skills)

def generate_suggestions(missing):
    suggestions = []
    for category, skills in skill_categories.items():
        cat_missing = [s for s in missing if s in skills]
        if cat_missing:
            suggestions.append(f"Improve {category} skills: {', '.join(cat_missing)}")
    return suggestions

def save_results(score, missing, suggestions):
    with open("output/result.txt", "w", encoding="utf-8") as f:
        f.write(f"Match Score: {score}%\n\n")

        f.write("Missing Skills:\n")
        if missing:
            for m in missing:
                f.write(f"- {m}\n")
        else:
            f.write("None\n")

        f.write("\nSuggestions:\n")
        if suggestions:
            for s in suggestions:
                f.write(f"- {s}\n")
        else:
            f.write("Resume is well aligned with the job role.\n")

import pdfplumber

import pdfplumber

def read_resume(file_path, file_type="txt"):
    if file_type == "pdf":
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    else:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()


# ---------- MAIN ----------
def main():
    # Update these paths to match your files
    resume_path = "data/resume.pdf" # or "data/resume.txt"
    job_path = "data/job.txt"

    if not os.path.exists(resume_path) or not os.path.exists(job_path):
        print(f"Error: Ensure {resume_path} and {job_path} exist in the 'data' folder.")
        return

    # Using your combined reading function
    resume_raw = read_file_content(resume_path)
    job_raw = read_file_content(job_path)

    resume_clean = clean_text(resume_raw)
    job_clean = clean_text(job_raw)

    # Calculate Scores
    tfidf = tfidf_score(resume_clean, job_clean)
    overlap = keyword_overlap_score(resume_clean, job_clean)
    final_score = round((tfidf * 0.7) + (overlap * 0.3), 2)
    # Skills Analysis
    skills = load_skills()
    missing = find_missing_skills(resume_clean, job_clean, skills)
    suggestions = generate_suggestions(missing)

    # Output
    print("-" * 30)
    print(f"MATCH SCORE: {final_score}%")
    print("-" * 30)

    print("\nMissing Skills identified in Job Description:")
    if missing:
        for m in missing: print(f" [ ] {m}")
    else:
        print(" None! You have all the matching keywords.")

    print("\nActionable Suggestions:")
    save_results(final_score, missing, suggestions)
    if suggestions:
        for s in suggestions: print(f" * {s}")
    else:
        print(" Resume is well aligned with the job role.")

if __name__ == "__main__":
    main()