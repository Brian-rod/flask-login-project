import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev_key_change_this")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URI", "mysql+mysqlconnector://root:@localhost:3306/flask_login_db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
