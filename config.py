import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:Asante!21@localhost:5432/Online_Exam"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "change-this-secret-key"