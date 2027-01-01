from django.http import HttpResponse


def resposta_pdf(conteudo, nome_arquivo):
    response = HttpResponse(conteudo, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="{nome_arquivo}"'
    return response
