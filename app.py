from flask import Flask, render_template, request
import PyPDF2
import os

app = Flask(__name__)

UPLOAD_FOLDER = 'resumes'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def analyze_resume(text):
    text = text.lower()
    reasons = []
    tips = []

    cgpa_ok = "cgpa" in text or "gpa" in text
    skills_ok = any(skill in text for skill in ["python", "java", "sql", "html"])

    if not cgpa_ok:
        reasons.append("CGPA not mentioned")
        tips.append("Add your CGPA clearly in education section")

    if not skills_ok:
        reasons.append("Required skills not found")
        tips.append("Add technical skills like Python, Java, SQL")

    if cgpa_ok and skills_ok:
        return "SELECTED", [], []

    return "REJECTED", reasons, tips


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['resume']
        if file:
            path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(path)

            pdf = open(path, 'rb')
            reader = PyPDF2.PdfReader(pdf)
            text = ""

            for page in reader.pages:
                text += page.extract_text()

            result, reasons, tips = analyze_resume(text)

            return render_template(
                'result.html',
                result=result,
                reasons=reasons,
                tips=tips
            )

    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)
