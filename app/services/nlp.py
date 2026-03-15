import fitz  # PyMuPDF
import spacy
from typing import List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load Spacy model (assume it's downloaded)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # Fallback/mock if model not present (e.g. during simple tests)
    import spacy.cli
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """Extract text from a PDF file provided as bytes."""
    text = ""
    try:
        # Open the PDF document
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text += page.get_text()
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
    return text.strip()

def extract_skills(text: str) -> List[str]:
    """
    A naive skill extraction using Spacy's noun phrases and recognized entities.
    In a real-world scenario, you would match against a large taxonomy of known skills.
    """
    doc = nlp(text.lower())
    
    # Simple predefined set for better results along with NER
    KNOWN_TECH_SKILLS = {
        "python", "java", "c++", "c#", "javascript", "typescript", "ruby", "go",
        "sql", "postgresql", "mysql", "mongodb", "aws", "docker", "kubernetes",
        "react", "angular", "vue", "fastapi", "django", "flask", "spring",
        "machine learning", "nlp", "deep learning", "pytorch", "tensorflow",
        "scikit-learn", "pandas", "numpy", "git", "ci/cd", "linux"
    }

    found_skills = set()
    
    # 1. Match against known skills
    for token in doc:
        if token.text in KNOWN_TECH_SKILLS:
            found_skills.add(token.text)
            
    # 2. Add recognizable noun chunks as potential skills (filtered loosely)
    for chunk in doc.noun_chunks:
        chunk_text = chunk.text.strip()
        if len(chunk_text) > 2 and len(chunk_text.split()) <= 2:
            if not any(char.isdigit() for char in chunk_text):
                found_skills.add(chunk_text)

    # Return top somewhat relevant looking set
    return list(found_skills)[:20]

def calculate_match_score(resume_text: str, job_description: str) -> float:
    """
    Calculate a similarity score between resume text and job description
    using TF-IDF and Cosine Similarity.
    """
    if not resume_text or not job_description:
        return 0.0
        
    documents = [resume_text, job_description]
    vectorizer = TfidfVectorizer(stop_words='english')
    
    try:
        tfidf_matrix = vectorizer.fit_transform(documents)
        cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        score = cosine_sim[0][0]
        # Normalize to 0-100 score
        return round(float(score) * 100, 2)
    except Exception as e:
        print(f"Error calculating similarity: {e}")
        return 0.0
