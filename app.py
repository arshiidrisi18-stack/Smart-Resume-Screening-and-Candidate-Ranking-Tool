import streamlit as st
import re
import requests
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(
    page_title="Smart Resume Screening",
    page_icon="📄",
    layout="wide"
)

SKILLS = [
    "python","java","c++","javascript","typescript","sql","mysql","postgresql",
    "mongodb","excel","power bi","tableau","machine learning","deep learning",
    "nlp","natural language processing","data analysis","pandas","numpy",
    "scikit-learn","tensorflow","pytorch","flask","django","fastapi",
    "streamlit","react","node.js","html","css","git","github","aws","azure",
    "docker","kubernetes","communication","leadership","project management",
    "marketing","finance","human resources","sales","management"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/151.0 Safari/537.36"
}

def clean(text):
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def find_skills(text):
    t = clean(text)
    return sorted({s for s in SKILLS if s in t})

def extract_pdf(file):
    try:
        reader = PdfReader(file)
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    except Exception as e:
        return ""

def extract_linkedin_jd(url):
    """Best-effort extraction from a publicly accessible LinkedIn job page.

    LinkedIn may require login, consent, or block automated requests.
    In those cases the UI tells the user to paste the visible JD text instead.
    """
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        raise ValueError("Please enter a complete URL starting with https://")

    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove non-content elements
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer"]):
        tag.decompose()

    title = ""
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()
    elif soup.title:
        title = soup.title.get_text(" ", strip=True)

    # LinkedIn job pages often expose useful content through JSON-LD.
    jsonld_text = []
    for tag in soup.find_all("script", type="application/ld+json"):
        if tag.string:
            jsonld_text.append(tag.string)

    candidates = []
    for selector in [
        ".description__text",
        ".show-more-less-html__markup",
        ".jobs-description__content",
        ".jobs-box__html-content",
        "main"
    ]:
        for node in soup.select(selector):
            txt = node.get_text("\n", strip=True)
            if len(txt) > 100:
                candidates.append(txt)

    body_text = "\n".join(candidates)
    if len(body_text) < 200:
        body_text = soup.get_text("\n", strip=True)

    # Remove repeated blank lines and obvious navigation noise.
    lines = [x.strip() for x in body_text.splitlines() if x.strip()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    if len(text) < 150:
        raise RuntimeError(
            "LinkedIn did not expose the job description to this request. "
            "This can happen when LinkedIn requires login or blocks automated access."
        )

    return title, text

def score_resumes(jd, resumes):
    names = list(resumes.keys())
    documents = [jd] + [resumes[n] for n in names]

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([clean(x) for x in documents])
    similarities = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    jd_skills = set(find_skills(jd))
    rows = []

    for name, similarity in zip(names, similarities):
        resume_skills = set(find_skills(resumes[name]))
        matched = sorted(jd_skills & resume_skills)
        missing = sorted(jd_skills - resume_skills)

        skill_score = (
            len(matched) / len(jd_skills) * 100
            if jd_skills else 0
        )

        final_score = round(
            float(similarity) * 70 + skill_score * 0.30, 2
        )

        rows.append({
            "Rank": 0,
            "Candidate": name,
            "Match Score": final_score,
            "Matched Skills": ", ".join(matched) if matched else "None detected",
            "Missing Skills": ", ".join(missing) if missing else "None detected",
            "Resume Skills": ", ".join(sorted(resume_skills)) if resume_skills else "None detected"
        })

    result = (
        pd.DataFrame(rows)
        .sort_values("Match Score", ascending=False)
        .reset_index(drop=True)
    )
    result["Rank"] = np.arange(1, len(result) + 1)
    return result

# ---------------- UI ----------------

st.title("📄 Smart Resume Screening & Candidate Ranking Tool")
st.caption(
    "LinkedIn Job Description extraction + NLP resume matching + candidate ranking"
)

with st.sidebar:
    st.header("⚙️ How it works")
    st.write("1. Paste a LinkedIn Job URL")
    st.write("2. Extract job details")
    st.write("3. Upload PDF resumes")
    st.write("4. Analyze candidates")
    st.write("5. Review ranking")
    st.write("6. Download CSV")
    st.divider()
    st.info(
        "LinkedIn can restrict automated page access. "
        "If extraction is blocked, paste the visible job description manually."
    )

st.subheader("1️⃣ LinkedIn Job Description")

url = st.text_input(
    "Paste LinkedIn Job URL",
    placeholder="https://www.linkedin.com/jobs/view/..."
)

c1, c2 = st.columns([1, 1])
with c1:
    extract_button = st.button(
        "🔗 Extract Job Details",
        type="primary",
        use_container_width=True
    )
with c2:
    clear_button = st.button(
        "🗑️ Clear",
        use_container_width=True
    )

if clear_button:
    st.session_state.pop("jd_text", None)
    st.session_state.pop("jd_title", None)
    st.rerun()

if extract_button:
    if not url.strip():
        st.error("Please paste a LinkedIn Job URL first.")
    else:
        with st.spinner("Trying to extract the public LinkedIn job details..."):
            try:
                title, jd_text = extract_linkedin_jd(url)
                st.session_state["jd_title"] = title
                st.session_state["jd_text"] = jd_text
                st.success("Job details extracted successfully.")
            except Exception as e:
                st.error(str(e))
                st.warning(
                    "LinkedIn sometimes blocks automated access. "
                    "You can still paste the job description below and continue."
                )

jd_value = st.session_state.get("jd_text", "")

st.subheader("2️⃣ Extracted Job Details")
jd = st.text_area(
    "Review/edit the extracted details before screening",
    value=jd_value,
    height=300,
    placeholder="Extracted LinkedIn job details will appear here..."
)

if st.session_state.get("jd_title"):
    st.info(f"Detected page title: {st.session_state['jd_title']}")

st.subheader("3️⃣ Upload Candidate Resumes")
uploads = st.file_uploader(
    "Upload one or more PDF resumes",
    type=["pdf"],
    accept_multiple_files=True
)

if uploads:
    st.success(f"{len(uploads)} resume(s) ready for screening.")

if st.button(
    "🚀 Analyze & Rank Candidates",
    type="primary",
    use_container_width=True
):
    if not jd.strip():
        st.error("Please extract or paste the Job Description.")
    elif not uploads:
        st.error("Please upload at least one PDF resume.")
    else:
        resumes = {}
        for file in uploads:
            text = extract_pdf(file)
            if text.strip():
                resumes[file.name] = text

        if not resumes:
            st.error("No readable text was found in the uploaded PDFs.")
        else:
            try:
                with st.spinner("Running NLP screening..."):
                    result = score_resumes(jd, resumes)
                st.session_state["result"] = result
                st.success("Candidate screening completed!")
            except Exception as e:
                st.error(f"Analysis error: {e}")

if "result" in st.session_state:
    df = st.session_state["result"]

    st.divider()
    st.subheader("📊 Candidate Ranking Dashboard")

    a, b, c, d = st.columns(4)
    a.metric("Candidates", len(df))
    b.metric("Top Score", f"{df.iloc[0]['Match Score']:.1f}%")
    c.metric("Average Score", f"{df['Match Score'].mean():.1f}%")
    d.metric("Shortlisted ≥70%", int((df["Match Score"] >= 70).sum()))

    st.dataframe(
        df[[
            "Rank", "Candidate", "Match Score",
            "Matched Skills", "Missing Skills"
        ]],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("🏆 Top Candidates")
    for _, row in df.head(3).iterrows():
        score = row["Match Score"]
        label = (
            "Strong Match" if score >= 70
            else "Moderate Match" if score >= 50
            else "Low Match"
        )
        with st.expander(
            f"#{int(row['Rank'])} — {row['Candidate']} — {score:.1f}%"
        ):
            st.write(f"**Assessment:** {label}")
            st.write(f"**Matched Skills:** {row['Matched Skills']}")
            st.write(f"**Missing Skills:** {row['Missing Skills']}")
            st.write(f"**Detected Resume Skills:** {row['Resume Skills']}")

    st.subheader("📈 Match Score Chart")
    st.bar_chart(df.set_index("Candidate")[["Match Score"]])

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Candidate Ranking Report",
        data=csv,
        file_name="candidate_ranking_report.csv",
        mime="text/csv",
        use_container_width=True
    )

st.divider()
st.caption(
    "Academic prototype — LinkedIn URL extraction is best-effort because "
    "LinkedIn may restrict automated access."
)
