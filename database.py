import psycopg2
import os

DATABASE_URL = os.getenv("DATABASE_URL")
DATABASE_URL = "postgresql://postgres:402222137@localhost:5432/gallery_db"
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

def get_connection():
    return psycopg2.connect(DATABASE_URL)
