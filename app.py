import streamlit as st
import tempfile
from matcher import (
    clean_text,
    tfidf_score,
    keyword_overlap_score,
    load_skills,
    find_missing_skills,
    generate_suggestions,
    read_resume
)

st.set_page_config(page_title="Smart Resume Matcher", layout="centered")

st.title("Smart Resume–Job Matcher")
st.write("Upload your resume and paste a job description to see how well they match.")

resume_file = st.file_uploader(
    "Upload Resume (PDF or TXT)",
    type=["pdf", "txt"]
)

job_text = st.text_area(
    "Paste Job Description",
    height=200
)

if st.button("Analyze"):
    if resume_file and job_text.strip():

        # Save uploaded resume temporarily
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(resume_file.read())
            temp_path = tmp.name

        # Read resume
        resume_raw = read_resume(
    temp_path,
    file_type=resume_file.name.split(".")[-1].lower()
)

        job_raw = job_text

        # Clean text
        resume_clean = clean_text(resume_raw)
        job_clean = clean_text(job_raw)

        # Scores
        tfidf = tfidf_score(resume_clean, job_clean)
        overlap = keyword_overlap_score(resume_clean, job_clean)
        final_score = round((tfidf * 0.7) + (overlap * 0.3), 2)

        # Skills
        skills = load_skills()
        missing = find_missing_skills(resume_clean, job_clean, skills)
        suggestions = generate_suggestions(missing)

        # Output
        st.subheader(f"Match Score: {final_score}%")

        st.subheader("Missing Skills")
        if missing:
            for m in missing:
                st.write("•", m)
        else:
            st.write("None")

        st.subheader("Suggestions")
        if suggestions:
            for s in suggestions:
                st.write("•", s)
        else:
            st.write("Resume is well aligned with the job role.")

    else:
        st.warning("Please upload a resume and paste a job description.")
