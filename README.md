# Movie & Book Review Site

Учебный веб-проект на Django для публикации обзоров, оценок и рецензий на фильмы и книги.

## Стек технологий
- **Backend:** Python, Django 6.1.4
- **База данных:** MySQL 8.4
- **Frontend:** HTML, Bootstrap 5
- **Медиафайлы:** Pillow (загрузка и хранение обложек)
- **Контейнеризация:** Docker, Docker Compose

## Основной функционал
- Каталог фильмов и книг с жанрами, поиском и фильтрацией.
- Пагинация списков фильмов, книг и отзывов.
- Добавление, редактирование и удаление отзывов с оценкой (от 1 до 10).
- Подсчёт среднего рейтинга для каждого фильма и книги.
- Система аутентификации и управления профилем (вход, выход, смена и сброс пароля).
- Разграничение прав доступа: управление каталогом доступно персоналу (`is_staff`), редактирование и удаление отзывов — авторам и персоналу.
- Загрузка и отображение обложек (`poster`) для фильмов и книг.

## Локальный запуск (без Docker)

1. Клонируйте репозиторий и перейдите в папку проекта:
   ```bash
   git clone https://github.com/bogdanchik147/movie-review-site.git
   cd movie-review-site
   ```

2. Создайте и активируйте виртуальное окружение:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   *(Для Linux/macOS: `source .venv/bin/activate`)*

3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

4. Настройте переменные окружения (создайте файл `.env` в корне проекта с параметрами подключения к MySQL 8.4 и `SECRET_KEY`).

5. Примените миграции и создайте суперпользователя:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. Запустите сервер разработки:
   ```bash
   python manage.py runserver
   ```
   Проект будет доступен по адресу: `http://127.0.0.1:8000/`.

## Запуск через Docker

```bash
docker compose config --quiet
docker compose up --build -d
```
Создание администратора:

```bash
docker compose exec web python manage.py createsuperuser
```
Применение миграций внутри контейнера (при необходимости):
```bash
docker compose exec web python manage.py migrate
```

## Проверка и тесты

Локально:
```bash
python manage.py check
python manage.py test accounts catalog --verbosity 2
```

В Docker:
```bash
docker compose exec web python manage.py test accounts catalog --verbosity 2
```

## Структура медиафайлов
Загружаемые обложки сохраняются в директорию `media/`:
- `media/posters/movies/` — обложки фильмов
- `media/posters/books/` — обложки книг

Папка `media/` и файл `.env` добавлены в `.gitignore` и `.dockerignore` и не должны попадать в репозиторий.