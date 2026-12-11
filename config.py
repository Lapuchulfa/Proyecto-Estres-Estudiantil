import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Config:
    DB_HOST = os.getenv('DB_HOST')
    DB_PORT = int(os.getenv('DB_PORT', 18799))
    DB_USER = os.getenv('DB_USER', "root")
    DB_PASSWORD = os.getenv('DB_PASSWORD', "")
    DB_NAME = os.getenv('DB_NAME', "estres_universitario")
    SECRET_KEY = os.getenv('SECRET_KEY', "")