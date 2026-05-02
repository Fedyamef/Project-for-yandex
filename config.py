import os
from dotenv import load_dotenv

load_dotenv()  # Загружаем переменные из .env файла


class Config:
    # Базовые настройки Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-for-testing'

    # База данных
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///cat_contest.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Загрузка файлов
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

    # TheCatAPI
    CAT_API_URL = 'https://api.thecatapi.com/v1/images/search'
    CAT_API_KEY = os.environ.get('CAT_API_KEY')  # Может быть None (и без ключа работает)