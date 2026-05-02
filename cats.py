import os
import uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from PIL import Image
from models import db, CatPhoto, Vote
from forms import CatPhotoForm

cats_bp = Blueprint('cats', __name__)


def save_photo(file, cat_name):
    """
    Сохраняет загруженное фото на диск с ресайзом
    Возвращает уникальное имя файла
    """
    # Определяем расширение файла
    ext = file.filename.rsplit('.', 1)[1].lower()
    # Генерируем уникальное имя (чтобы файлы не перезаписывались)
    filename = f"{uuid.uuid4().hex}.{ext}"

    # Полный путь для сохранения
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)

    # Сохраняем файл
    file.save(filepath)

    # Ресайзим изображение (уменьшаем размер для экономии места)
    try:
        with Image.open(filepath) as img:
            # Ограничиваем размер 800x800 пикселей
            img.thumbnail((800, 800))
            img.save(filepath, optimize=True, quality=85)
    except Exception as e:
        print(f"Ошибка обработки изображения: {e}")

    return filename


@cats_bp.route('/')
def index():
    """Главная страница — галерея всех котов с пагинацией"""
    page = request.args.get('page', 1, type=int)
    # 12 фото на страницу, сортировка от новых к старым
    photos = CatPhoto.query.order_by(CatPhoto.upload_date.desc()).paginate(page=page, per_page=12)
    return render_template('index.html', photos=photos)


@cats_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    """Страница загрузки нового фото"""
    form = CatPhotoForm()
    if form.validate_on_submit():
        # Сохраняем фото
        filename = save_photo(form.photo.data, form.cat_name.data)

        # Создаём запись в БД
        photo = CatPhoto(
            filename=filename,
            original_filename=form.photo.data.filename,
            cat_name=form.cat_name.data,
            description=form.description.data,
            user_id=current_user.id
        )
        db.session.add(photo)
        db.session.commit()

        flash(f'Фото кота {form.cat_name.data} успешно загружено!', 'success')
        return redirect(url_for('cats.index'))

    return render_template('upload.html', form=form)


@cats_bp.route('/vote/<int:photo_id>', methods=['POST'])
@login_required
def vote(photo_id):
    """Обработка голосования"""
    photo = CatPhoto.query.get_or_404(photo_id)

    # Нельзя голосовать за своё фото
    if photo.user_id == current_user.id:
        flash('Нельзя голосовать за своего кота!', 'warning')
        return redirect(url_for('cats.index'))

    # Проверяем, не голосовал ли уже пользователь
    existing_vote = Vote.query.filter_by(user_id=current_user.id, photo_id=photo_id).first()
    if existing_vote:
        flash('Вы уже голосовали за это фото!', 'warning')
        return redirect(url_for('cats.index'))

    # Создаём голос
    vote = Vote(user_id=current_user.id, photo_id=photo_id)
    db.session.add(vote)

    # Увеличиваем счётчик голосов у фото
    photo.votes_count += 1
    db.session.commit()

    flash('Голос учтён! Спасибо за поддержку котика', 'success')
    return redirect(url_for('cats.index'))


@cats_bp.route('/leaderboard')
def leaderboard():
    """Топ-10 котов по количеству голосов"""
    top_photos = CatPhoto.query.order_by(CatPhoto.votes_count.desc()).limit(10).all()
    return render_template('leaderboard.html', top_photos=top_photos)


@cats_bp.route('/my_uploads')
@login_required
def my_uploads():
    """Страница с фото текущего пользователя"""
    photos = CatPhoto.query.filter_by(user_id=current_user.id).order_by(CatPhoto.upload_date.desc()).all()
    return render_template('my_uploads.html', photos=photos)


@cats_bp.route('/delete_photo/<int:photo_id>', methods=['POST'])
@login_required
def delete_photo(photo_id):
    """Удаление своего фото"""
    photo = CatPhoto.query.get_or_404(photo_id)

    # Проверяем права
    if photo.user_id != current_user.id:
        flash('Нельзя удалить чужое фото', 'danger')
        return redirect(url_for('cats.index'))

    # Удаляем файл с диска
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], photo.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    # Удаляем запись из БД (голоса удалятся автоматически благодаря cascade)
    db.session.delete(photo)
    db.session.commit()

    flash('Фото удалено', 'success')
    return redirect(url_for('cats.my_uploads'))