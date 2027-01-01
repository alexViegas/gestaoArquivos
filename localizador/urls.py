from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='login', permanent=False)),
    path('health/', views.health_check, name='health_check'),

    path('login/', auth_views.LoginView.as_view(
        template_name='localizador/login.html',
        redirect_authenticated_user=True,
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('selecionar_categoria/', views.select_category, name='select_category'),
]
