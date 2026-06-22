# dcrm/website/views.py
"""
Vistas del sistema CRM (Django CRM).
Arquitectura MVC: Las vistas actúan como Controladores que coordinan
entre los Modelos (datos) y las Plantillas (presentación).

Patrones implementados:
- Template Method: Las vistas siguen la plantilla get/post de Django.
- Decorator: Uso de decoradores @login_required_custom y @role_required.
- Strategy: La lógica de validación varía según el formulario utilizado.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse

from .forms import SignUpForm, AddRecordForm, UserRoleForm
from .models import Record, UserProfile
from .decorators import login_required_custom, role_required


# ─── Vista Principal (Home / Dashboard) ───────────────────────────────────────

def home(request):
    """
    Vista principal del sistema.
    - Si no está autenticado: muestra el formulario de login.
    - Si está autenticado: muestra el listado paginado de registros.

    Soporta peticiones AJAX (SPA) retornando solo el bloque de contenido.
    """
    records_list = Record.objects.all().order_by('-created_at')
    paginator = Paginator(records_list, 8)
    page_number = request.GET.get('page')
    records = paginator.get_page(page_number)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Seguridad: verificar que los campos no estén vacíos
        if not username or not password:
            messages.error(request, '⚠️ Usuario y contraseña son obligatorios.')
            return redirect('home')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            try:
                role_display = user.profile.get_role_display()
            except Exception:
                role_display = 'Usuario'
            messages.success(
                request,
                f'✨ ¡Bienvenido, {user.get_full_name() or user.username}! '
                f'Acceso como {role_display}.'
            )
            return redirect('home')
        else:
            messages.error(request, '❌ Credenciales inválidas. Verifica usuario y contraseña.')
            return redirect('home')

    return render(request, 'home.html', {'records': records})


# ─── Autenticación ────────────────────────────────────────────────────────────

def logout_user(request):
    """Cierra la sesión del usuario y redirige al inicio."""
    username = request.user.username if request.user.is_authenticated else ''
    logout(request)
    messages.success(request, f'👋 ¡Hasta pronto, {username}! Sesión cerrada correctamente.')
    return redirect('home')


def register_user(request):
    """
    Vista de registro de nuevos usuarios.
    Patrón Template Method: procesa POST (crear usuario) o GET (mostrar formulario).
    El primer usuario registrado obtiene automáticamente el rol de administrador.
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            try:
                role_display = user.profile.get_role_display()
            except Exception:
                role_display = 'Usuario'
            messages.success(
                request,
                f'🎉 ¡Registro exitoso! Bienvenido al sistema. Tu rol: {role_display}.'
            )
            return redirect('home')
        else:
            messages.error(request, '⚠️ Corrige los errores del formulario.')
    else:
        form = SignUpForm()

    return render(request, 'register.html', {'form': form})


# ─── CRUD de Registros ────────────────────────────────────────────────────────

@login_required_custom
def add_record(request):
    """
    Crea un nuevo registro de cliente.
    Acceso: Admin y Editor.
    Patrón Decorator: @login_required_custom verifica autenticación.
    """
    # Control de roles: solo admin y editor pueden crear registros
    try:
        user_role = request.user.profile.role
    except Exception:
        user_role = None

    if user_role not in ('admin', 'editor'):
        messages.error(request, '⛔ Solo los editores y administradores pueden agregar registros.')
        return redirect('home')

    if request.method == 'POST':
        form = AddRecordForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Registro agregado correctamente.')
            return redirect('home')
        else:
            messages.error(request, '⚠️ Verifica los datos ingresados.')
    else:
        form = AddRecordForm()

    return render(request, 'add_record.html', {'form': form})


@login_required_custom
def customer_record(request, pk):
    """
    Muestra el detalle de un registro específico.
    Acceso: Todos los usuarios autenticados (admin, editor, viewer).
    """
    record = get_object_or_404(Record, id=pk)
    return render(request, 'record.html', {'customer_record': record})


@role_required('admin')
def delete_record(request, pk):
    """
    Elimina un registro del sistema.
    Acceso: Solo Administradores.
    Patrón Decorator: @role_required('admin') restringe el acceso.
    """
    record = get_object_or_404(Record, id=pk)
    nombre = str(record)
    record.delete()
    messages.success(request, f'🗑️ Registro de "{nombre}" eliminado correctamente.')
    return redirect('home')


@login_required_custom
def update_record(request, pk):
    """
    Actualiza un registro existente.
    Acceso: Admin y Editor.
    """
    try:
        user_role = request.user.profile.role
    except Exception:
        user_role = None

    if user_role not in ('admin', 'editor'):
        messages.error(request, '⛔ No tienes permisos para editar registros.')
        return redirect('home')

    current_record = get_object_or_404(Record, id=pk)
    form = AddRecordForm(request.POST or None, instance=current_record)

    if form.is_valid():
        form.save()
        messages.success(request, '✅ Registro actualizado correctamente.')
        return redirect('home')

    return render(request, 'update_record.html', {'form': form, 'record': current_record})


# ─── Gestión de Usuarios (Solo Admin) ─────────────────────────────────────────

@role_required('admin')
def manage_users(request):
    """
    Vista de administración de usuarios y roles.
    Solo accesible para administradores.
    Patrón: Command — cada cambio de rol es un comando ejecutado sobre el perfil.
    """
    users = User.objects.select_related('profile').all().order_by('username')
    return render(request, 'manage_users.html', {'users': users})


@role_required('admin')
def change_user_role(request, user_id):
    """Cambia el rol de un usuario. Solo para administradores."""
    target_user = get_object_or_404(User, id=user_id)

    # No permitir que el admin se cambie su propio rol
    if target_user == request.user:
        messages.error(request, '⚠️ No puedes cambiar tu propio rol.')
        return redirect('manage_users')

    if request.method == 'POST':
        form = UserRoleForm(request.POST, instance=target_user.profile)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'✅ Rol de "{target_user.username}" actualizado a '
                f'"{target_user.profile.get_role_display()}".'
            )
            return redirect('manage_users')
    else:
        form = UserRoleForm(instance=target_user.profile)

    return render(request, 'change_role.html', {
        'form': form,
        'target_user': target_user
    })


# ─── API endpoints para SPA ───────────────────────────────────────────────────

def login_user(request):
    """Placeholder requerido por la URL existente."""
    return redirect('home')
