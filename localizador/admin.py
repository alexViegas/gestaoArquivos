from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import NumeroPassivoDisponivel, Usuario


class UsuarioCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ("username", "email", "cpf_usuario", "groups")


class UsuarioChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Usuario
        fields = "__all__"


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    form = UsuarioChangeForm
    add_form = UsuarioCreationForm
    list_display = ("username", "first_name", "last_name", "email", "cpf_usuario", "status_usuario", "is_staff")
    list_filter = ("status_usuario", "is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("username", "first_name", "last_name", "email", "cpf_usuario")
    fieldsets = UserAdmin.fieldsets + (
        ("Dados do sistema", {"fields": ("cpf_usuario", "status_usuario")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "cpf_usuario", "groups", "password1", "password2"),
        }),
    )


@admin.register(NumeroPassivoDisponivel)
class NumeroPassivoDisponivelAdmin(admin.ModelAdmin):
    list_display = ("numero", "tipo")
    list_filter = ("tipo",)
