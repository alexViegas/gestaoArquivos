from django.contrib.auth.backends import ModelBackend


class UsuarioAtivoBackend(ModelBackend):
    """Além de ``is_active``, respeita o campo ``status_usuario`` (Inativo não entra)."""

    def user_can_authenticate(self, user):
        return super().user_can_authenticate(user) and user.status_usuario == 'A'
