from django.apps import AppConfig
from django.db.models.signals import post_migrate


class LocalizadorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'localizador'
    verbose_name = 'Usuários e numeração'

    def ready(self):
        from .perfis import criar_perfis

        post_migrate.connect(criar_perfis, dispatch_uid="localizador.criar_perfis")
