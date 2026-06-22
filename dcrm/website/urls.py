from django.urls import path
from . import views

"""
URLs del sistema CRM.
Patrón: Front Controller — todas las rutas pasan por un único punto de entrada
(urls.py) que delega a las vistas correspondientes.
"""

urlpatterns = [
    # ── Autenticación ──────────────────────────────────────────────────────────
    path('', views.home, name='home'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('register/', views.register_user, name='register'),

    # ── CRUD de Registros ──────────────────────────────────────────────────────
    path('add_record/', views.add_record, name='add_record'),
    path('record/<int:pk>/', views.customer_record, name='record'),
    path('delete_record/<int:pk>/', views.delete_record, name='delete_record'),
    path('update_record/<int:pk>/', views.update_record, name='update_record'),

    # ── Administración de Usuarios (Solo Admin) ────────────────────────────────
    path('manage_users/', views.manage_users, name='manage_users'),
    path('change_role/<int:user_id>/', views.change_user_role, name='change_role'),
]
