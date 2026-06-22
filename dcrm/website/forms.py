# dcrm/website/forms.py
"""
Formularios del sistema CRM.
Patrón de Diseño: ModelForm — genera formularios automáticamente a partir de modelos
aplicando el principio DRY (Don't Repeat Yourself). Django inspecciona el modelo
y crea automáticamente los campos, validadores y widgets correspondientes.

Patrón Template Method: Los métodos clean_<field>() siguen la plantilla de
validación de Django, donde cada subclase puede sobreescribir pasos específicos.
"""
import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Record, UserProfile


# ─── Expresiones Regulares (Constantes) ───────────────────────────────────────
REGEX_USERNAME    = re.compile(r'^[a-zA-Z0-9_]{4,20}$')
REGEX_PASSWORD    = re.compile(r'^(?=.*[A-Z])(?=.*\d).{8,}$')
REGEX_NAME        = re.compile(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-]{2,50}$')
REGEX_PHONE       = re.compile(r'^\+?[\d\s\-\(\)]{7,15}$')
REGEX_EMAIL       = re.compile(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$')
REGEX_ZIP         = re.compile(r'^\d{3,10}$')
REGEX_ADDRESS     = re.compile(r'^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ\s\.\,\#\-]{5,100}$')
REGEX_CITY_STATE  = re.compile(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-]{2,50}$')


# ─── Formulario de Registro de Usuario ────────────────────────────────────────

class SignUpForm(UserCreationForm):
    """
    Formulario de registro de nuevos usuarios.
    Hereda de UserCreationForm (patrón Template Method de Django).
    Añade validaciones con expresiones regulares para seguridad.
    """
    email = forms.EmailField(
        required=True,
        label="Correo Electrónico",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com',
            'id': 'id_email',
        })
    )
    first_name = forms.CharField(
        max_length=50,
        required=True,
        label="Nombre",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tu nombre',
            'id': 'id_first_name',
        })
    )
    last_name = forms.CharField(
        max_length=50,
        required=True,
        label="Apellido",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Tu apellido',
            'id': 'id_last_name',
        })
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Aplicar clase Bootstrap a todos los campos (patrón DRY)
        for field_name, field in self.fields.items():
            field.widget.attrs.setdefault('class', 'form-control')
            field.help_text = ''
        # Placeholder específicos para campos de contraseña
        self.fields['username'].widget.attrs.update({
            'placeholder': 'Ej: usuario_123',
            'id': 'id_username',
            'maxlength': '20',
            # Seguridad: solo permite alfanumérico y guión bajo
            'pattern': r'^[a-zA-Z0-9_]{4,20}$',
        })
        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Mínimo 8 chars, 1 mayúscula, 1 número',
            'id': 'id_password1',
            # Seguridad: restringe caracteres especiales peligrosos
            'maxlength': '50',
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Repite tu contraseña',
            'id': 'id_password2',
            'maxlength': '50',
        })

    # ── Validaciones con Expresiones Regulares ─────────────────────────────────

    def clean_username(self):
        """Valida username: solo alfanumérico y guión bajo, 4-20 caracteres."""
        username = self.cleaned_data.get('username', '')
        if not REGEX_USERNAME.match(username):
            raise forms.ValidationError(
                'El usuario debe tener entre 4 y 20 caracteres. '
                'Solo letras, números y guión bajo (_). Sin espacios ni símbolos.'
            )
        return username

    def clean_first_name(self):
        """Valida nombre: solo letras y espacios."""
        first_name = self.cleaned_data.get('first_name', '')
        if not REGEX_NAME.match(first_name):
            raise forms.ValidationError(
                'El nombre solo puede contener letras, espacios y guiones.'
            )
        return first_name

    def clean_last_name(self):
        """Valida apellido: solo letras y espacios."""
        last_name = self.cleaned_data.get('last_name', '')
        if not REGEX_NAME.match(last_name):
            raise forms.ValidationError(
                'El apellido solo puede contener letras, espacios y guiones.'
            )
        return last_name

    def clean_email(self):
        """Valida formato de correo electrónico con regex."""
        email = self.cleaned_data.get('email', '')
        if not REGEX_EMAIL.match(email):
            raise forms.ValidationError('Ingresa un correo electrónico válido.')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Este correo ya está registrado en el sistema.')
        return email

    def clean_password1(self):
        """
        Valida contraseña con regex:
        - Mínimo 8 caracteres
        - Al menos 1 letra mayúscula
        - Al menos 1 número
        - Sin caracteres especiales peligrosos (XSS/SQLi)
        """
        password = self.cleaned_data.get('password1', '')
        # Bloquear caracteres peligrosos
        dangerous_chars = re.compile(r"[<>&\"'`;\\]")
        if dangerous_chars.search(password):
            raise forms.ValidationError(
                'La contraseña no puede contener caracteres especiales peligrosos '
                '( < > & " \' ` ; \\ ).'
            )
        if not REGEX_PASSWORD.match(password):
            raise forms.ValidationError(
                'La contraseña debe tener mínimo 8 caracteres, '
                'al menos una letra mayúscula y al menos un número.'
            )
        return password


# ─── Formulario de Registro de Clientes ───────────────────────────────────────

class AddRecordForm(forms.ModelForm):
    """
    Formulario para crear/editar registros de clientes.
    Patrón ModelForm: Django genera los campos automáticamente
    desde el modelo Record (principio DRY).
    """
    class Meta:
        model = Record
        fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'city', 'state', 'zip_code']
        labels = {
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'email': 'Correo Electrónico',
            'phone': 'Teléfono',
            'address': 'Dirección',
            'city': 'Ciudad',
            'state': 'Departamento/Estado',
            'zip_code': 'Código Postal',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'Ej: Juan', 'id': 'id_rec_first_name'}),
            'last_name':  forms.TextInput(attrs={'placeholder': 'Ej: García', 'id': 'id_rec_last_name'}),
            'email':      forms.EmailInput(attrs={'placeholder': 'correo@ejemplo.com', 'id': 'id_rec_email'}),
            'phone':      forms.TextInput(attrs={'placeholder': 'Ej: +57 300 1234567', 'id': 'id_rec_phone'}),
            'address':    forms.TextInput(attrs={'placeholder': 'Calle 123 # 45-67', 'id': 'id_rec_address'}),
            'city':       forms.TextInput(attrs={'placeholder': 'Bogotá', 'id': 'id_rec_city'}),
            'state':      forms.TextInput(attrs={'placeholder': 'Cundinamarca', 'id': 'id_rec_state'}),
            'zip_code':   forms.TextInput(attrs={'placeholder': '110010', 'id': 'id_rec_zip'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Aplicar clase Bootstrap a todos los campos (patrón DRY)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    # ── Validaciones con Expresiones Regulares ─────────────────────────────────

    def clean_first_name(self):
        value = self.cleaned_data.get('first_name', '')
        if not REGEX_NAME.match(value):
            raise forms.ValidationError('Solo letras, espacios y guiones. (2-50 caracteres)')
        return value

    def clean_last_name(self):
        value = self.cleaned_data.get('last_name', '')
        if not REGEX_NAME.match(value):
            raise forms.ValidationError('Solo letras, espacios y guiones. (2-50 caracteres)')
        return value

    def clean_email(self):
        value = self.cleaned_data.get('email', '')
        if not REGEX_EMAIL.match(value):
            raise forms.ValidationError('Ingresa un correo electrónico válido.')
        return value

    def clean_phone(self):
        """Valida teléfono: permite números, +, espacios, guiones, paréntesis."""
        value = self.cleaned_data.get('phone', '')
        if not REGEX_PHONE.match(value):
            raise forms.ValidationError(
                'Teléfono inválido. Use formato: +57 300 1234567 (7-15 dígitos).'
            )
        return value

    def clean_address(self):
        value = self.cleaned_data.get('address', '')
        if not REGEX_ADDRESS.match(value):
            raise forms.ValidationError(
                'Dirección inválida. Solo letras, números, espacios y: . , # -'
            )
        return value

    def clean_city(self):
        value = self.cleaned_data.get('city', '')
        if not REGEX_CITY_STATE.match(value):
            raise forms.ValidationError('La ciudad solo puede contener letras y espacios.')
        return value

    def clean_state(self):
        value = self.cleaned_data.get('state', '')
        if not REGEX_CITY_STATE.match(value):
            raise forms.ValidationError('El departamento/estado solo puede contener letras y espacios.')
        return value

    def clean_zip_code(self):
        """Valida código postal: solo numérico."""
        value = self.cleaned_data.get('zip_code', '')
        if not REGEX_ZIP.match(value):
            raise forms.ValidationError('El código postal debe ser solo numérico (3-10 dígitos).')
        return value


# ─── Formulario de Gestión de Roles ───────────────────────────────────────────

class UserRoleForm(forms.ModelForm):
    """
    Formulario para que el administrador cambie el rol de un usuario.
    Solo accesible para usuarios con rol 'admin'.
    """
    class Meta:
        model = UserProfile
        fields = ['role']
        labels = {'role': 'Rol del usuario'}
        widgets = {
            'role': forms.Select(attrs={'class': 'form-select', 'id': 'id_role'}),
        }