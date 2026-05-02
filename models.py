from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Модель пользователя"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Связи с другими таблицами
    photos = db.relationship('CatPhoto', backref='owner', lazy=True, cascade='all, delete-orphan')
    votes = db.relationship('Vote', backref='user', lazy=True, cascade='all, delete-orphan')


class CatPhoto(db.Model):
    """Модель фотографии кота"""
    __tablename__ = 'cat_photos'

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    original_filename = db.Column(db.String(200))
    cat_name = db.Column(db.String(100))
    description = db.Column(db.Text)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    votes_count = db.Column(db.Integer, default=0)  # Денормализованное поле для быстрых запросов

    votes = db.relationship('Vote', backref='cat_photo', lazy=True, cascade='all, delete-orphan')


class Vote(db.Model):
    """Модель голоса (связь пользователь->фото)"""
    __tablename__ = 'votes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    photo_id = db.Column(db.Integer, db.ForeignKey('cat_photos.id'), nullable=False)
    voted_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Запрещаем голосовать дважды за одно фото
    __table_args__ = (db.UniqueConstraint('user_id', 'photo_id', name='unique_vote'),)