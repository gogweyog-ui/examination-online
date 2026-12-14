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

if __name__ == '__main__':
    app.run(debug=True)