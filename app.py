from openpyxl import Workbook
from io import BytesIO
from flask import send_file

from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from models import db, Question, Option, Student, Attempt, StudentAnswer
from models import db, Question, Option, Student, Attempt, StudentAnswer

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = 'alice-secret-key-123'  # needed for login session
db.init_app(app)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('name') or request.form.get('full_name')
        email = request.form.get('email')
        if not name or not email:
            return render_template('index.html', error="Please enter name and email")
        student = Student.query.filter_by(email=email).first()
        if not student:
            student = Student(full_name=name, email=email)
            db.session.add(student)
            db.session.commit()
        session['student_id'] = student.id
        session['student_name'] = student.full_name
        # --- PREVENT RE-TAKE ---
        existing = Attempt.query.filter_by(student_id=student.id).first()
        if existing:
            pct = round(existing.score / existing.total * 100, 1) if existing.total else 0
            grade = 'A' if pct >= 80 else 'B' if pct >= 70 else 'C' if pct >= 60 else 'D' if pct >= 50 else 'F'
            return render_template('result.html', score=existing.score, total=existing.total, percentage=pct, grade=grade, name=student.full_name, already_done=True)
        return redirect(url_for('exam'))
    return render_template('index.html')

@app.route('/exam')
def exam():
    if 'student_id' not in session:
        return redirect(url_for('index'))

    # Block re-take
    if Attempt.query.filter_by(student_id=session['student_id']).first():
        return redirect(url_for('index'))

    questions = Question.query.all()
    return render_template('exam.html', questions=questions)



@app.route('/submit', methods=['POST'])
def submit():
    if 'student_id' not in session:
        return redirect(url_for('index'))

    questions = Question.query.all()
    total = len(questions)
    score = 0
    for q in questions:
        selected_id = request.form.get(f'question_{q.id}')
        if selected_id:
            option = Option.query.get(int(selected_id))
            if option and option.is_correct:
                score += 1

    # --- Grade + Percentage ---
    percentage = round((score / total * 100), 1) if total > 0 else 0
    if percentage >= 80:
        grade = 'A'
    elif percentage >= 70:
        grade = 'B'
    elif percentage >= 60:
        grade = 'C'
    elif percentage >= 50:
        grade = 'D'
    else:
        grade = 'F'

    attempt = Attempt(student_id=session['student_id'], score=score, total=total)
    db.session.add(attempt)
    db.session.commit()

    return render_template('result.html', score=score, total=total, 
                           percentage=percentage, grade=grade, 
                           name=session.get('student_name'))


@app.route('/admin')
def admin():
    students = Student.query.all()
    attempts = Attempt.query.order_by(Attempt.created_at.desc()).all()
    return render_template('admin.html', students=students, attempts=attempts)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

with app.app_context():
    db.create_all()
    # AUTO-SEED - weka maswali kama hakuna
    if Question.query.count() == 0:
        questions_data = [
            ("What is the capital city of Tanzania?", "Geography", [("Dodoma", True), ("Dar es Salaam", False), ("Arusha", False), ("Mwanza", False)]),
            ("Which is the largest lake in Africa?", "Geography", [("Lake Tanganyika", False), ("Lake Victoria", True), ("Lake Nyasa", False), ("Lake Kivu", False)]),
            ("Mount Kilimanjaro is located in which region?", "Geography", [("Arusha", False), ("Kilimanjaro", True), ("Mbeya", False), ("Tanga", False)]),
            ("Which river is the longest in the world?", "Geography", [("Amazon", False), ("Nile", True), ("Congo", False), ("Zambezi", False)]),
            ("What is the main cause of soil erosion?", "Geography", [("Deforestation", True), ("Rainfall", False), ("Farming", False), ("Wind", False)]),
            ("What does CPU stand for?", "Computer Studies", [("Central Processing Unit", True), ("Computer Personal Unit", False), ("Central Print Unit", False), ("Control Processing Unit", False)]),
            ("Which device is used to input data?", "Computer Studies", [("Monitor", False), ("Printer", False), ("Keyboard", True), ("Speaker", False)]),
            ("What does HTML stand for?", "Computer Studies", [("Hyper Text Markup Language", True), ("High Text Machine Language", False), ("Hyperlink Text Mode Language", False), ("Home Tool Markup Language", False)]),
            ("Which software is used to browse the internet?", "Computer Studies", [("MS Word", False), ("Chrome", True), ("Excel", False), ("Paint", False)]),
            ("What is the full form of RAM?", "Computer Studies", [("Random Access Memory", True), ("Read Access Memory", False), ("Run All Memory", False), ("Rapid Access Machine", False)]),
            ("What is 15 + 27?", "Mathematics", [("42", True), ("32", False), ("41", False), ("52", False)]),
            ("What is 8 x 9?", "Mathematics", [("72", True), ("64", False), ("81", False), ("70", False)]),
            ("What is 100 divided by 4?", "Mathematics", [("20", False), ("25", True), ("30", False), ("40", False)]),
            ("What is the square root of 144?", "Mathematics", [("11", False), ("12", True), ("14", False), ("16", False)]),
            ("If a triangle has angles 90, 60, what is the third angle?", "Mathematics", [("30", True), ("40", False), ("45", False), ("60", False)]),
            ("Choose the correct plural of 'child'", "English", [("Childs", False), ("Children", True), ("Childes", False), ("Childrens", False)]),
            ("Which word is a verb?", "English", [("Beautiful", False), ("Quickly", False), ("Run", True), ("Happy", False)]),
            ("What is the past tense of 'go'?", "English", [("Goed", False), ("Gone", False), ("Went", True), ("Going", False)]),
            ("Choose the correct spelling:", "English", [("Recieve", False), ("Receive", True), ("Receeve", False), ("Receve", False)]),
            ("What is the opposite of 'hot'?", "English", [("Warm", False), ("Cold", True), ("Big", False), ("Fast", False)]),
        ]
        for text, subject, options in questions_data:
            q = Question(text=text, subject=subject, marks=1)
            db.session.add(q)
            db.session.flush()
            for opt_text, is_correct in options:
                db.session.add(Option(text=opt_text, is_correct=is_correct, question_id=q.id))
        db.session.commit()

@app.route('/admin/download_excel')
def download_excel():
    if not session.get('admin'):
        return redirect('/admin/login')
    
    conn = get_db()
    rows = conn.execute('SELECT name, email, score, total, percentage, grade, timestamp FROM attempts ORDER BY timestamp DESC').fetchall()
    conn.close()

    wb = Workbook()
    ws = wb.active
    ws.title = "Alice Exam Report"
    
    # Header
    ws.append(["Alice Secondary School - Exam Report"])
    ws.append([])
    ws.append(["Name", "Email", "Score", "Total", "Percentage (%)", "Grade", "Date"])
    
    for r in rows:
        ws.append([r[0], r[1], r[2], r[3], r[4], r[5], r[6]])
    
    # Weka upana mzuri
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 10
    ws.column_dimensions['D'].width = 10
    ws.column_dimensions['E'].width = 15
    ws.column_dimensions['F'].width = 10
    ws.column_dimensions['G'].width = 22

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(output, as_attachment=True, download_name="Alice_Exam_Report.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")







if __name__ == '__main__':
    app.run(debug=True)