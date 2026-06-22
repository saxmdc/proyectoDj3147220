# dcrm/website/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Record(models.Model):
    """
    Modelo principal del CRM. Almacena la información de cada cliente/contacto.
    Patrón: Active Record — el modelo encapsula tanto datos como lógica de acceso a BD.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    first_name = models.CharField(max_length=50, verbose_name="Nombre")
    last_name = models.CharField(max_length=50, verbose_name="Apellido")
    email = models.CharField(max_length=100, verbose_name="Correo")
    phone = models.CharField(max_length=15, verbose_name="Teléfono")
    address = models.CharField(max_length=100, verbose_name="Dirección")
    city = models.CharField(max_length=50, verbose_name="Ciudad")
    state = models.CharField(max_length=50, verbose_name="Estado/Dpto")
    zip_code = models.CharField(max_length=20, verbose_name="Código Postal")

    class Meta:
        verbose_name = "Registro"
        verbose_name_plural = "Registros"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class UserProfile(models.Model):
    """
    Extensión del modelo User de Django mediante relación OneToOne.
    Implementa el sistema de roles del sistema.
    Patrón: Decorator (extiende funcionalidad de User sin modificarlo).
    Patrón: Observer (usa señales Django para creación automática).
    """
    ROLE_CHOICES = [
        ('admin', '🔑 Administrador'),
        ('editor', '✏️ Editor'),
        ('viewer', '👁️ Visualizador'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name="Usuario"
    )
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='viewer',
        verbose_name="Rol"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuario"

    def __str__(self):
        return f"{self.user.username} — {self.get_role_display()}"

    def is_admin(self):
        """Verifica si el usuario tiene rol de administrador."""
        return self.role == 'admin'

    def is_editor(self):
        """Verifica si el usuario tiene rol de editor o admin."""
        return self.role in ('admin', 'editor')

    def is_viewer(self):
        """Cualquier usuario autenticado puede ver (viewer, editor, admin)."""
        return True


# ─── Señales (Patrón Observer) ────────────────────────────────────────────────

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Señal: Crea automáticamente un UserProfile cuando se crea un nuevo User.
    El primer usuario registrado en el sistema recibe rol de 'admin'.
    """
    if created:
        role = 'admin' if User.objects.count() == 1 else 'viewer'
        UserProfile.objects.create(user=instance, role=role)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Señal: Guarda el UserProfile cuando se guarda el User."""
    if hasattr(instance, 'profile'):
        instance.profile.save()