from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('menu/', views.menu, name='menu'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('crea-profilo/', views.creaCustomer, name='crea-profilo'),
    path('personale', views.personale, name='personale'),
    path('magazzino/', views.magazzino, name='magazzino'),
    path('retrobottega/', views.retrobottega, name='retrobottega'),
    path('profilo/', views.profilo, name='profilo'),
    path('segnalazione/', views.segnalazione, name='segnalazione'),
    path('area-segnalazioni/', views.segnalazioni_baristi, name='area-segnalazioni'),
    path('cancella-profilo/', views.cancella_profilo, name='cancella_profilo'),
]