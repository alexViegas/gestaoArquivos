from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render


@login_required
def select_category(request):
    return render(request, 'localizador/select_category.html')


def health_check(request):
    """Endpoint simples de verificação (substitui o antigo wrapper Flask)."""
    return JsonResponse({
        'status': 'healthy',
        'service': 'Sistema de Gestão de Arquivos Escolares',
    })
