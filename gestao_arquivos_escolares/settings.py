"""
Configurações do projeto gestao_arquivos_escolares.

Valores sensíveis/variáveis por ambiente são lidos de variáveis de ambiente:

    DJANGO_SECRET_KEY            chave secreta (OBRIGATÓRIA quando DJANGO_DEBUG=False)
    DJANGO_DEBUG                 True/False (padrão: True, ideal só para desenvolvimento)
    DJANGO_ALLOWED_HOSTS         lista separada por vírgula (padrão: localhost,127.0.0.1,[::1])
    DJANGO_CSRF_TRUSTED_ORIGINS  lista separada por vírgula (ex.: https://arquivo.escola.gov.br)
    DJANGO_TIME_ZONE             padrão: America/Sao_Paulo
"""

import os
from pathlib import Path

from django.contrib.messages import constants as message_constants
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(nome, padrao=False):
    valor = os.environ.get(nome)
    if valor is None:
        return padrao
    return valor.strip().lower() in {"1", "true", "t", "yes", "y", "sim", "s", "on"}


def _env_list(nome, padrao=""):
    return [
        item.strip()
        for item in os.environ.get(nome, padrao).split(",")
        if item.strip()
    ]


# ---------------------------------------------------------------------------
# Segurança
# ---------------------------------------------------------------------------
DEBUG = _env_bool("DJANGO_DEBUG", True)

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "django-insecure-chave-somente-para-desenvolvimento"
    else:
        raise ImproperlyConfigured(
            "Defina a variável de ambiente DJANGO_SECRET_KEY em produção."
        )

ALLOWED_HOSTS = _env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]")
CSRF_TRUSTED_ORIGINS = _env_list("DJANGO_CSRF_TRUSTED_ORIGINS")


# ---------------------------------------------------------------------------
# Aplicações
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "localizador",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "gestao_arquivos_escolares.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "gestao_arquivos_escolares.wsgi.application"


# ---------------------------------------------------------------------------
# Banco de dados
# ---------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# ---------------------------------------------------------------------------
# Autenticação
# ---------------------------------------------------------------------------
AUTH_USER_MODEL = "localizador.Usuario"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Sem LOGIN_URL o @login_required redireciona para /accounts/login/ (que não existe -> 404).
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "select_category"
LOGOUT_REDIRECT_URL = "login"


# ---------------------------------------------------------------------------
# Internacionalização
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "pt-br"
TIME_ZONE = os.environ.get("DJANGO_TIME_ZONE", "America/Sao_Paulo")
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Arquivos estáticos e de mídia
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Os documentos enviados NÃO são servidos diretamente por URL pública: são entregues
# por uma view protegida por login (localizador.views.documentos.visualizar_documento_view).
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# ---------------------------------------------------------------------------
# Mensagens (o Bootstrap usa "danger", não "error")
# ---------------------------------------------------------------------------
MESSAGE_TAGS = {message_constants.ERROR: "danger"}


DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
