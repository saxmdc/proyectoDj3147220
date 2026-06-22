# dcrm/website/admin.py
"""
Configuración del panel de administración de Django.
Registra los modelos Record y UserProfile para administración
desde el panel de Django (/admin/).

Patrón: Facade — el admin de Django proporciona una interfaz simplificada
para operaciones CRUD sobre los modelos sin código adicional.
"""
from django.contrib import admin
from .models import Record, UserProfile


@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
    """Configuración del admin para el modelo Record."""
    list_display  = ['first_name', 'last_name', 'email', 'phone', 'city', 'created_at']
    list_filter   = ['city', 'state', 'created_at']
    search_fields = ['first_name', 'last_name', 'email', 'phone']
    ordering      = ['-created_at']
    date_hierarchy = 'created_at'
    list_per_page = 20


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Configuración del admin para el modelo UserProfile."""
    list_display  = ['user', 'role', 'created_at']
    list_filter   = ['role']
    search_fields = ['user__username', 'user__email']
    ordering      = ['user__username']
    list_per_page = 20
