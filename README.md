# Smart Resume Screening and Candidate Ranking Tool

## Main Feature

This version allows the recruiter to paste a **LinkedIn Job URL**.

The application attempts to extract the publicly available job details from the URL. The extracted content can be reviewed/edited and then used as the Job Description for resume screening.

### Workflow

```text
LinkedIn Job URL
       ↓
Extract Job Details
       ↓
Review/Edit JD
       ↓
Upload PDF Resumes
       ↓
TF-IDF + Cosine Similarity
       ↓
Skill Matching
       ↓
Candidate Ranking
       ↓
CSV Report
```

## Important LinkedIn Note

LinkedIn may require login, consent, or block automated requests. Therefore, URL extraction is implemented as a **best-effort public-page extractor**. If LinkedIn blocks the request, the application shows an error and lets you paste the visible job description manually.

## Installation

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Example LinkedIn URL

```text
https://www.linkedin.com/jobs/view/1234567890/
```

Use a publicly accessible job URL.

## Screening Method

Final Score:

```text
70% × TF-IDF Cosine Similarity
+
30% × Job Skill Coverage
```

This is an academic prototype and should support, not replace, human hiring decisions.

## GitHub

```powershell
git init
git add .
git commit -m "Smart Resume Screening Tool"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```
