from app import app, db
from models import Question, Option

questions_data = [
    # GEOGRAPHY - 5
    ("What is the capital city of Tanzania?", "Geography", [
        ("Dodoma", True), ("Dar es Salaam", False), ("Arusha", False), ("Mwanza", False)]),
    ("Which is the largest lake in Africa?", "Geography", [
        ("Lake Tanganyika", False), ("Lake Victoria", True), ("Lake Nyasa", False), ("Lake Kivu", False)]),
    ("Mount Kilimanjaro is located in which region?", "Geography", [
        ("Arusha", False), ("Kilimanjaro", True), ("Mbeya", False), ("Tanga", False)]),
    ("Which river is the longest in the world?", "Geography", [
        ("Amazon", False), ("Nile", True), ("Congo", False), ("Zambezi", False)]),
    ("What is the main cause of soil erosion?", "Geography", [
        ("Deforestation", True), ("Rainfall", False), ("Farming", False), ("Wind", False)]),

    # COMPUTER STUDIES - 5
    ("What does CPU stand for?", "Computer Studies", [
        ("Central Processing Unit", True), ("Computer Personal Unit", False), ("Central Print Unit", False), ("Control Processing Unit", False)]),
    ("Which device is used to input data?", "Computer Studies", [
        ("Monitor", False), ("Printer", False), ("Keyboard", True), ("Speaker", False)]),
    ("What does HTML stand for?", "Computer Studies", [
        ("Hyper Text Markup Language", True), ("High Text Machine Language", False), ("Hyperlink Text Mode Language", False), ("Home Tool Markup Language", False)]),
    ("Which software is used to browse the internet?", "Computer Studies", [
        ("MS Word", False), ("Chrome", True), ("Excel", False), ("Paint", False)]),
    ("What is the full form of RAM?", "Computer Studies", [
        ("Random Access Memory", True), ("Read Access Memory", False), ("Run All Memory", False), ("Rapid Access Machine", False)]),

    # MATHEMATICS - 5
    ("What is 15 + 27?", "Mathematics", [
        ("42", True), ("32", False), ("41", False), ("52", False)]),
    ("What is 8 x 9?", "Mathematics", [
        ("72", True), ("64", False), ("81", False), ("70", False)]),
    ("What is 100 divided by 4?", "Mathematics", [
        ("20", False), ("25", True), ("30", False), ("40", False)]),
    ("What is the square root of 144?", "Mathematics", [
        ("11", False), ("12", True), ("14", False), ("16", False)]),
    ("If a triangle has angles 90, 60, what is the third angle?", "Mathematics", [
        ("30", True), ("40", False), ("45", False), ("60", False)]),

    # ENGLISH - 5
    ("Choose the correct plural of 'child'", "English", [
        ("Childs", False), ("Children", True), ("Childes", False), ("Childrens", False)]),
    ("Which word is a verb?", "English", [
        ("Beautiful", False), ("Quickly", False), ("Run", True), ("Happy", False)]),
    ("What is the past tense of 'go'?", "English", [
        ("Goed", False), ("Gone", False), ("Went", True), ("Going", False)]),
    ("Choose the correct spelling:", "English", [
        ("Recieve", False), ("Receive", True), ("Receeve", False), ("Receve", False)]),
    ("What is the opposite of 'hot'?", "English", [
        ("Warm", False), ("Cold", True), ("Big", False), ("Fast", False)]),
]

with app.app_context():
    # Clear old questions
    Option.query.delete()
    Question.query.delete()
    db.session.commit()

    for text, subject, options in questions_data:
        q = Question(text=text, subject=subject, marks=1)
        db.session.add(q)
        db.session.flush()
        for opt_text, is_correct in options:
            db.session.add(Option(text=opt_text, is_correct=is_correct, question_id=q.id))
    db.session.commit()
    print(f"Seeded {len(questions_data)} questions successfully!")