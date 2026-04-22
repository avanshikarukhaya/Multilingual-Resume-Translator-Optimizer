#Gen AI Project- app2.py, pages-> index2.html, result.html, resources-> style1.css, requirements.txt 
#Run -> pip install flask deep-translator PyPDF2 python-docx -> python app2.py -> http://127.0.0.1:5000/

from flask import Flask, render_template, request
from deep_translator import GoogleTranslator
import PyPDF2
from docx import Document
app = Flask(
    __name__,
    template_folder='pages',
    static_folder='resources'
)
def extract_txt(file):
    return file.read().decode('utf-8')
def extract_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text
    return text
def extract_docx(file):
    doc = Document(file)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text
def optimize_resume(text):
    suggestions = []
    if len(text.split()) < 100:
        suggestions.append("Resume is too short. Add more details about projects and skills.")

    if "project" not in text.lower():
        suggestions.append("Add project experience section.")
    if "python" in text.lower() and "machine learning" not in text.lower():
        suggestions.append("Highlight Machine Learning experience with Python.")
    if not suggestions:
        suggestions.append("Your resume looks well structured!")
    return suggestions
@app.route('/')
def home():
    return render_template('index2.html')
@app.route('/process', methods=['POST'])
def process():
    try:
        language = request.form['language']
        resume_text = ""
        file = request.files.get('file')
        if file and file.filename != "":
            filename = file.filename.lower()
            if filename.endswith('.txt'):
                resume_text = extract_txt(file)
            elif filename.endswith('.pdf'):
                resume_text = extract_pdf(file)
            elif filename.endswith('.docx'):
                resume_text = extract_docx(file)
            else:
                return "Unsupported file type. Please upload PDF, DOCX, or TXT."

        elif request.form.get('resume'):
            resume_text = request.form['resume']
        else:
            return "Please upload a file or enter text."
        translated = GoogleTranslator(
            source='auto',
            target=language
        ).translate(resume_text)
        suggestions = optimize_resume(resume_text)
        return render_template(
            'result.html',
            original=resume_text,
            translated=translated,
            suggestions=suggestions,
            language=language
        )
    except Exception as e:
        return f"Error occurred: {str(e)}"
if __name__ == "__main__":
    app.run(debug=True)