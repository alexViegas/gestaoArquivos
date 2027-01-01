from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import (
    Aluno_Arquivo,
    Contato,
    Contrato,
    DocumentoVinculado,
    NumeroPassivoDisponivel,
    Pendencia,
    Profissional_Arquivo,
    Usuario,
)


class UsuarioCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ("username", "email", "cpf_usuario")


class UsuarioChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Usuario
        fields = "__all__"


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    form = UsuarioChangeForm
    add_form = UsuarioCreationForm
    list_display = ("username", "first_name", "last_name", "email", "cpf_usuario", "status_usuario", "is_staff")
    list_filter = ("status_usuario", "is_staff", "is_superuser", "is_active")
    search_fields = ("username", "first_name", "last_name", "email", "cpf_usuario")
    fieldsets = UserAdmin.fieldsets + (
        ("Dados do sistema", {"fields": ("cpf_usuario", "status_usuario")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "cpf_usuario", "password1", "password2"),
        }),
    )


@admin.register(Aluno_Arquivo)
class AlunoArquivoAdmin(admin.ModelAdmin):
    list_display = ("nome_aluno", "cod_sistema", "cpf", "localizacao_arquivo", "status_arquivo_aluno", "usuario")
    list_filter = ("status_arquivo_aluno",)
    search_fields = ("nome_aluno", "cpf", "cod_sistema")
    ordering = ("nome_aluno",)


@admin.register(Profissional_Arquivo)
class ProfissionalArquivoAdmin(admin.ModelAdmin):
    list_display = ("nome_profissional", "cpf", "localizacao_arquivo", "status_arquivo_profissional", "usuario")
    list_filter = ("status_arquivo_profissional",)
    search_fields = ("nome_profissional", "cpf")
    ordering = ("nome_profissional",)


@admin.register(Contrato)
class ContratoAdmin(admin.ModelAdmin):
    list_display = ("profissional_arquivo", "matricula", "funcao", "dt_inicial", "dt_final", "tipo_contrato")
    search_fields = ("profissional_arquivo__nome_profissional", "matricula", "funcao")


@admin.register(Contato)
class ContatoAdmin(admin.ModelAdmin):
    list_display = ("aluno_arquivo", "pessoa_contato", "telefone")
    search_fields = ("aluno_arquivo__nome_aluno", "pessoa_contato", "telefone")


@admin.register(Pendencia)
class PendenciaAdmin(admin.ModelAdmin):
    list_display = ("aluno_arquivo", "tipo_pendencia", "dt_lancamento_pendencia", "descricao")
    list_filter = ("tipo_pendencia",)
    search_fields = ("aluno_arquivo__nome_aluno", "tipo_pendencia", "descricao")


@admin.register(DocumentoVinculado)
class DocumentoVinculadoAdmin(admin.ModelAdmin):
    list_display = ("nome_arquivo", "tipo_arquivo", "content_type", "object_id", "data_upload")
    list_filter = ("content_type", "tipo_arquivo")
    search_fields = ("nome_arquivo", "descricao")


@admin.register(NumeroPassivoDisponivel)
class NumeroPassivoDisponivelAdmin(admin.ModelAdmin):
    list_display = ("numero", "tipo")
    list_filter = ("tipo",)
