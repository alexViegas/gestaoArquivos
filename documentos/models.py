from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from localizador.models import get_upload_path


class DocumentoVinculado(models.Model):
    id_documento = models.AutoField(primary_key=True)

    nome_arquivo = models.CharField(max_length=255)
    arquivo = models.FileField(upload_to=get_upload_path)
    data_upload = models.DateTimeField(auto_now_add=True)

    tipo_arquivo = models.CharField(max_length=50, blank=True)
    descricao = models.TextField(blank=True, null=True)

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    class Meta:
        db_table = "localizador_documentovinculado"  # nome de quando havia um app só
        verbose_name = "documento vinculado"
        verbose_name_plural = "documentos vinculados"

    def __str__(self):
        return self.nome_arquivo

    def save(self, *args, **kwargs):
        if not self.nome_arquivo:
            self.nome_arquivo = self.arquivo.name

        if not self.tipo_arquivo and self.arquivo.name:
            parts = self.arquivo.name.split(".")
            if len(parts) > 1:
                self.tipo_arquivo = parts[-1].upper()

        super().save(*args, **kwargs)


@receiver(post_delete, sender=DocumentoVinculado)
def documento_vinculado_post_delete(sender, instance, **kwargs):
    """Remove o arquivo físico sempre que o registro for apagado (inclusive em cascata)."""
    if instance.arquivo:
        instance.arquivo.delete(save=False)
