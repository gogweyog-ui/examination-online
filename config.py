import os

class Config:
    DATABASE_URL = os.getenv("DATABASE_URL")
    if DATABASE_URL:
        if DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        # Kwenye Render (hakuna DATABASE_URL) tumia SQLite
        # Kwenye kompyuta yako, kama unataka Postgres, weka DATABASE_URL kwenye .env
        SQLALCHEMY_DATABASE_URI = "sqlite:///exam.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "change-this-secret-key"