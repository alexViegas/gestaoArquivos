from django.contrib import admin

from .models import Aluno_Arquivo, Contato, Pendencia


@admin.register(Aluno_Arquivo)
class AlunoArquivoAdmin(admin.ModelAdmin):
    list_display = ("nome_aluno", "cod_sistema", "cpf", "localizacao_arquivo", "status_arquivo_aluno", "usuario")
    list_filter = ("status_arquivo_aluno",)
    search_fields = ("nome_aluno", "cpf", "cod_sistema")
    ordering = ("nome_aluno",)


@admin.register(Contato)
class ContatoAdmin(admin.ModelAdmin):
    list_display = ("aluno_arquivo", "pessoa_contato", "telefone")
    search_fields = ("aluno_arquivo__nome_aluno", "pessoa_contato", "telefone")


@admin.register(Pendencia)
class PendenciaAdmin(admin.ModelAdmin):
    list_display = ("aluno_arquivo", "tipo_pendencia", "dt_lancamento_pendencia", "descricao")
    list_filter = ("tipo_pendencia",)
    search_fields = ("aluno_arquivo__nome_aluno", "tipo_pendencia", "descricao")
