"""
URL configuration for sitotis project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView

handler403 = 'tisaneria.views.errore403'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('tisaneria.urls')),
    path('login/', auth_views.LoginView.as_view(
        template_name='login.html',
        success_url='/index/'), name='login'),
    path('logout/', LogoutView.as_view(next_page='index'), name='logout'),
    path('cambia-password/', auth_views.PasswordChangeView.as_view(
        template_name='tisaneria/cambia-password.html',
        success_url='/profilo/' # Dove va l'utente dopo il cambio?
    ), name='cambia-password'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
