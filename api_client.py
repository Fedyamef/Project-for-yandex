import requests
from flask import Blueprint, render_template, current_app

# Создаём отдельный Blueprint для API-функций
api_bp = Blueprint('api', __name__)


def get_random_cat_image():
    """
    Получает случайное фото кота из TheCatAPI
    Возвращает URL изображения или None при ошибке
    """
    try:
        headers = {}
        # Если есть API ключ, добавляем его в заголовки
        if current_app.config.get('CAT_API_KEY'):
            headers['x-api-key'] = current_app.config['CAT_API_KEY']

        response = requests.get(
            current_app.config['CAT_API_URL'],
            headers=headers,
            timeout=10  # Таймаут на случай медленного интернета
        )

        # Проверяем успешность запроса
        response.raise_for_status()

        data = response.json()
        if data and len(data) > 0:
            return data[0].get('url')
        return None

    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к TheCatAPI: {e}")
        return None


@api_bp.route('/random-cat')
def random_cat():
    """Страница со случайным котом из API"""
    cat_image_url = get_random_cat_image()
    return render_template('cat_api.html', cat_image_url=cat_image_url)