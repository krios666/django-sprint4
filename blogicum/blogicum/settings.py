import os
from pathlib import Path

# BASE_DIR — это путь к корню проекта (папка, где лежит manage.py).
# Path(__file__) — путь к текущему файлу (settings.py).
# .resolve() — абсолютный путь.
# .parent — папка blogicum/blogicum.
# .parent.parent — папка blogicum (корень).
BASE_DIR = Path(__file__).resolve().parent.parent

# Секретный ключ для криптографических подписей.
SECRET_KEY = 'django-insecure-blogicum-local-study-project-only'

DEBUG = os.getenv('DJANGO_DEBUG') == '1'
CSRF_FAILURE_VIEW = 'pages.views.csrf_failure'
LOGIN_URL = 'login'

# Список хостов, которым разрешено обращаться к сайту.
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

# Список установленных приложений.
INSTALLED_APPS = [
    'core',                        # Абстрактные модели (PublishedCreatedModel)
    'django.contrib.admin',        # Админка
    'django.contrib.auth',         # Аутентификация и авторизация
    'django.contrib.contenttypes', # Типы контента
    'django.contrib.sessions',     # Сессии
    'django.contrib.messages',     # Сообщения
    'django.contrib.staticfiles',  # Статические файлы
    'blog.apps.BlogConfig',        # Приложение blog
    'pages.apps.PagesConfig',      # Приложение pages
    'django_bootstrap5',           # Библиотека Bootstrap
]

# Middleware — промежуточные обработчики запросов.
# Каждый проходит запрос и ответ по цепочке.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',          # Безопасность
    'django.contrib.sessions.middleware.SessionMiddleware',   # Сессии
    'django.middleware.common.CommonMiddleware',              # Общие вещи
    'django.middleware.csrf.CsrfViewMiddleware',              # CSRF-защита
    'django.contrib.auth.middleware.AuthenticationMiddleware',# Пользователь
    'django.contrib.messages.middleware.MessageMiddleware',   # Сообщения
    'django.middleware.clickjacking.XFrameOptionsMiddleware', # Защита от clickjacking
]

# Путь к главному файлу маршрутизации.
ROOT_URLCONF = 'blogicum.urls'

# Настройки шаблонов.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Где искать шаблоны
        'APP_DIRS': True,                  # Искать в templates/ приложений
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Путь к WSGI-приложению.
WSGI_APPLICATION = 'blogicum.wsgi.application'

# Настройки базы данных (SQLite).
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    },
}

# Валидаторы паролей.
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Язык и часовой пояс.
LANGUAGE_CODE = 'ru-RU'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Статика: URL и папка.
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Тип первичного ключа по умолчанию.
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Куда перенаправлять после входа.
LOGIN_REDIRECT_URL = '/'

# Почта: файловый бэкенд (письма сохраняются в sent_emails/).
EMAIL_BACKEND = 'django.core.mail.backends.filebased.EmailBackend'
EMAIL_FILE_PATH = BASE_DIR / 'sent_emails'

# Медиа: URL и папка для загруженных файлов.
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Переменная для тестов (они её ищут).
TEMPLATES_DIR = BASE_DIR / 'templates'