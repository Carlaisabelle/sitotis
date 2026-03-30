from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import TisaneriaUser, Tisana, Segnalazione

class TisaneriaUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Informazioni Tisaneria', {'fields': ('ruolo',)}),
    )
    list_display = ['username', 'email', 'ruolo', 'is_superuser']
    
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

class SegnalazioneAdmin(admin.ModelAdmin):
    readonly_fields = ['autore', 'messaggio', 'nota_del']
    def has_delete_permission(self, request, obj=None):
        return False

admin.site.register(TisaneriaUser, TisaneriaUserAdmin)
admin.site.register(Tisana)
admin.site.register(Segnalazione, SegnalazioneAdmin)

# Register your models here.
