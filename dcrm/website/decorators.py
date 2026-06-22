# dcrm/website/decorators.py
"""
Decoradores para control de acceso basado en roles.
Patrón de Diseño: Decorator — añade comportamiento de autorización a las vistas
sin modificar su lógica principal.
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def login_required_custom(view_func):
    """
    Decorador que verifica que el usuario esté autenticado.
    Redirige al home con mensaje de error si no lo está.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, '🔒 Debes iniciar sesión para acceder a esta sección.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def role_required(*roles):
    """
    Decorador de fábrica (Factory) para verificar roles específicos.
    Uso: @role_required('admin') o @role_required('admin', 'editor')
    
    Patrón: Decorator + Factory Method.
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, '🔒 Debes iniciar sesión para acceder.')
                return redirect('home')
            try:
                user_role = request.user.profile.role
            except Exception:
                messages.error(request, '❌ Tu cuenta no tiene un perfil de rol asignado.')
                return redirect('home')

            if user_role not in roles:
                messages.error(
                    request,
                    f'⛔ No tienes permisos para esta acción. '
                    f'Se requiere rol: {" o ".join(roles)}.'
                )
                return redirect('home')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
