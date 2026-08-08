# SMART RESUME SCREENING AND CANDIDATE RANKING TOOL

## Abstract

The Smart Resume Screening and Candidate Ranking Tool is an NLP-based web application developed to assist the initial recruitment screening process. The system accepts a LinkedIn Job URL, attempts to extract publicly available job details, allows the recruiter to review the extracted content, and compares it with multiple uploaded PDF resumes.

The application uses TF-IDF vectorization, cosine similarity and skill matching to calculate a candidate match score. Candidates are then ranked according to relevance and the results can be downloaded as a CSV report.

## 1. Problem Statement

Recruiters may receive many resumes for a single vacancy. Manually comparing each resume with the job requirements can consume considerable time. A screening assistant can reduce repetitive work by identifying resumes that have stronger textual and skill-level similarity to the job description.

## 2. Objectives

- Accept a LinkedIn job URL.
- Extract publicly accessible job details.
- Allow extracted job details to be reviewed and edited.
- Upload multiple candidate resumes in PDF format.
- Compare resumes with the job description.
- Identify matched and missing skills.
- Generate candidate match scores.
- Rank candidates.
- Export results as CSV.

## 3. Technologies Used

- Python
- Streamlit
- Requests
- BeautifulSoup
- PyPDF2
- Pandas
- NumPy
- Scikit-learn
- TF-IDF
- Cosine Similarity

## 4. System Workflow

1. Recruiter pastes a LinkedIn job URL.
2. System sends a request to the public page.
3. BeautifulSoup extracts readable job-page text.
4. Recruiter reviews/edits the extracted Job Description.
5. Recruiter uploads PDF resumes.
6. PyPDF2 extracts resume text.
7. Text is cleaned.
8. TF-IDF vectors are generated.
9. Cosine similarity is calculated.
10. Skills are matched against the Job Description.
11. A combined score is generated.
12. Candidates are sorted by score.
13. Results are shown in the dashboard and can be downloaded.

## 5. Scoring Formula

The prototype uses:

Final Score = (TF-IDF Similarity × 70) + (Skill Coverage × 30)

This weighting is configurable in the source code.

## 6. System Architecture

```text
+----------------------+
| Recruiter            |
+----------+-----------+
           |
           v
+----------------------+
| LinkedIn Job URL     |
+----------+-----------+
           |
           v
+----------------------+
| URL Text Extraction  |
| Requests + BS4       |
+----------+-----------+
           |
           v
+----------------------+
| Job Description      |
| Review / Edit        |
+----------+-----------+
           |
           v
+----------------------+
| PDF Resume Upload    |
+----------+-----------+
           |
           v
+----------------------+
| PDF Text Extraction  |
+----------+-----------+
           |
           v
+----------------------+
| NLP Processing       |
| TF-IDF               |
| Cosine Similarity    |
+----------+-----------+
           |
           v
+----------------------+
| Skill Matching       |
+----------+-----------+
           |
           v
+----------------------+
| Candidate Ranking    |
+----------+-----------+
           |
           v
+----------------------+
| CSV Report           |
+----------------------+
```

## 7. Functional Requirements

- LinkedIn URL input
- Job-detail extraction
- Job Description editing
- PDF resume upload
- Text extraction
- Similarity calculation
- Skill matching
- Ranking
- Score visualization
- CSV download

## 8. Limitations

LinkedIn can restrict automated requests or require authentication. The application therefore cannot guarantee extraction from every LinkedIn page. The interface provides a manual paste fallback.

The system uses a predefined skill dictionary and TF-IDF. It does not have complete semantic understanding of every job title, synonym or career path.

## 9. Future Scope

- DOCX support
- Semantic embeddings
- Transformer/LLM-based matching
- Database integration
- Recruiter authentication
- Candidate profile storage
- Advanced analytics
- Cloud deployment
- Human-review workflow
- Fairness and bias monitoring

## 10. Conclusion

The project demonstrates a practical application of NLP in recruitment. It combines job-detail extraction, PDF resume processing, similarity analysis and skill matching into a single Streamlit dashboard. The tool can help recruiters organize and prioritize initial resume review while keeping the final hiring decision with a human reviewer.
