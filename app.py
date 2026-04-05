from flask import Flask, render_template, request
import PyPDF2
import docx

app = Flask(__name__)

SKILLS = [
    "python", "java", "javascript", "sql", "machine learning", "deep learning",
    "react", "node.js", "communication", "leadership", "excel", "power bi",
    "tableau", "c++", "html", "css", "git", "docker", "aws", "data analysis",
    "tensorflow", "pytorch", "flask", "django", "mongodb", "postgresql",
    "rest api", "agile", "scrum", "figma", "typescript", "kotlin", "swift"
]

def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted
    return text.lower()

def extract_text_from_docx(file):
    doc = docx.Document(file)
    return " ".join([para.text for para in doc.paragraphs]).lower()

def analyze_resume(name, text, job_desc):
    job_desc_lower = job_desc.lower()
    job_skills = [s for s in SKILLS if s in job_desc_lower]
    if not job_skills:
        job_skills = SKILLS
    matched = [s for s in job_skills if s in text]
    missing = [s for s in job_skills if s not in text]
    score = round((len(matched) / len(job_skills)) * 100) if job_skills else 0
    return {"name": name, "score": score, "matched": matched, "missing": missing}

@app.route("/", methods=["GET", "POST"])
def index():
    results = []
    if request.method == "POST":
        job_desc = request.form.get("job_desc", "")
        files = request.files.getlist("resume")
        for file in files:
            filename = file.filename
            if not filename:
                continue
            try:
                if filename.lower().endswith(".pdf"):
                    text = extract_text_from_pdf(file)
                elif filename.lower().endswith(".docx"):
                    text = extract_text_from_docx(file)
                else:
                    continue
                results.append(analyze_resume(filename, text, job_desc))
            except Exception as e:
                print(f"Error processing {filename}: {e}")
        results.sort(key=lambda x: x["score"], reverse=True)
    return render_template("index.html", results=results)

if __name__ == "__main__":
    app.run(debug=True)