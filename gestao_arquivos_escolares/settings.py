"""
Configurações do projeto gestao_arquivos_escolares.

Valores sensíveis/variáveis por ambiente são lidos de variáveis de ambiente:

    DJANGO_SECRET_KEY            chave secreta (OBRIGATÓRIA quando DJANGO_DEBUG=False)
    DJANGO_DEBUG                 True/False (padrão: True, ideal só para desenvolvimento)
    DJANGO_ALLOWED_HOSTS         lista separada por vírgula (padrão: localhost,127.0.0.1,[::1])
    DJANGO_CSRF_TRUSTED_ORIGINS  lista separada por vírgula (ex.: https://arquivo.escola.gov.br)
    DJANGO_HTTPS                 True quando o site for acessado por https (padrão: False)
    DJANGO_TIME_ZONE             padrão: America/Cuiaba (horário de Mato Grosso)

Elas também podem ficar em um arquivo ".env" na raiz (modelo em ".env.example").
"""

import os
from pathlib import Path

from django.contrib.messages import constants as message_constants
from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")  # variáveis já definidas no sistema têm prioridade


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


def _chave_de_desenvolvimento():
    """Chave aleatória desta máquina, guardada fora do Git para manter as sessões."""
    arquivo = BASE_DIR / ".chave_desenvolvimento"
    if not arquivo.exists():
        arquivo.write_text(get_random_secret_key(), encoding="utf-8")
    return arquivo.read_text(encoding="utf-8").strip()


# ---------------------------------------------------------------------------
# Segurança
# ---------------------------------------------------------------------------
DEBUG = _env_bool("DJANGO_DEBUG", True)

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = _chave_de_desenvolvimento()
    else:
        raise ImproperlyConfigured(
            "Defina a variável de ambiente DJANGO_SECRET_KEY em produção."
        )

ALLOWED_HOSTS = _env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]")
CSRF_TRUSTED_ORIGINS = _env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

# Só com https: em http o navegador não devolveria os cookies e o login não funcionaria.
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = _env_bool("DJANGO_HTTPS")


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
    "localizador",    # usuários, perfis, numeração e telas comuns
    "estudantes",
    "profissionais",
    "documentos",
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
if not DEBUG:
    # Serve os estáticos em produção; precisa vir logo após o SecurityMiddleware.
    # (Em desenvolvimento o próprio runserver já faz isso.)
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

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
AUTHENTICATION_BACKENDS = ["localizador.backends.UsuarioAtivoBackend"]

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
TIME_ZONE = os.environ.get("DJANGO_TIME_ZONE", "America/Cuiaba")
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Arquivos estáticos e de mídia
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
if not DEBUG:
    # Comprime e versiona os estáticos; exige "collectstatic" antes de subir o sistema.
    STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
    }

# Os documentos enviados NÃO são servidos diretamente por URL pública: são entregues
# por uma view protegida por login (documentos.views.visualizar_documento_view).
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# ---------------------------------------------------------------------------
# Mensagens (o Bootstrap usa "danger", não "error")
# ---------------------------------------------------------------------------
MESSAGE_TAGS = {message_constants.ERROR: "danger"}


DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
