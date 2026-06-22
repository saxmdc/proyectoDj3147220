# 🚀 Django CRM — Sistema de Gestión de Clientes

> Sistema web desarrollado con **Django 5** y **MySQL** que implementa un CRM (Customer Relationship Management) con control de acceso basado en roles, validaciones con expresiones regulares y navegación tipo SPA.

---

## 📋 Tabla de Contenidos

- [Descripción del Proyecto](#-descripción-del-proyecto)
- [Tecnologías Utilizadas](#-tecnologías-utilizadas)
- [Funcionalidades](#-funcionalidades)
- [Sistema de Roles](#-sistema-de-roles)
- [Validaciones con Regex](#-validaciones-con-expresiones-regulares)
- [Instalación](#-instalación-paso-a-paso)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Patrones de Diseño](#-patrones-de-diseño-implementados)
- [Diagramas UML](#-diagramas-uml)
- [Seguridad](#-seguridad)

---

## 📌 Descripción del Proyecto

Django CRM es una aplicación web de gestión de clientes/contactos que permite a múltiples usuarios con diferentes roles interactuar con la base de datos de clientes de forma segura y controlada. 

El sistema implementa:
- ✅ Autenticación con sistema de **3 roles** diferenciados
- ✅ **CRUD completo** de registros de clientes
- ✅ Navegación **SPA** (Single Page Application) sin recargas
- ✅ **Bootstrap 5.3 local** sin dependencias de CDN externas
- ✅ **Validaciones con expresiones regulares** en todos los campos
- ✅ **Seguridad** en campos críticos (username y contraseña)
- ✅ Diseño premium con **dark mode** y **glassmorphism**

---

## 🛠️ Tecnologías Utilizadas

| Tecnología | Versión | Uso |
|---|---|---|
| **Python** | 3.13+ | Lenguaje de programación principal |
| **Django** | 5.0 | Framework web (MVC) |
| **MySQL / MariaDB** | 8.0+ | Base de datos (vía XAMPP) |
| **PyMySQL** | 1.1.2 | Conector Python → MySQL |
| **Bootstrap** | 5.3.3 | Framework CSS (instalado **localmente**) |
| **Bootstrap Icons** | 1.11.3 | Iconografía (instalado **localmente**) |
| **JavaScript ES6+** | Nativo | Lógica SPA + validaciones frontend |
| **HTML5** | — | Estructura semántica |
| **CSS3** | — | Variables, animaciones, glassmorphism |

---

## ⚙️ Funcionalidades

### 🔐 Autenticación y Sesiones
- Login y logout con mensajes de feedback
- Sesiones con expiración al cerrar el navegador
- Protección CSRF en todos los formularios
- Restricción de acceso por rol en cada vista

### 📋 CRUD de Registros
| Operación | Endpoint | Roles permitidos |
|---|---|---|
| **Listar** (Read) | `GET /` | Admin, Editor, Viewer |
| **Ver detalle** (Read) | `GET /record/<pk>/` | Admin, Editor, Viewer |
| **Crear** (Create) | `POST /add_record/` | Admin, Editor |
| **Actualizar** (Update) | `POST /update_record/<pk>/` | Admin, Editor |
| **Eliminar** (Delete) | `GET /delete_record/<pk>/` | **Solo Admin** |

### 👥 Gestión de Usuarios
| Operación | Endpoint | Roles permitidos |
|---|---|---|
| **Ver usuarios** | `GET /manage_users/` | **Solo Admin** |
| **Cambiar rol** | `POST /change_role/<id>/` | **Solo Admin** |

---

## 👑 Sistema de Roles

El sistema implementa **3 niveles de acceso**:

```
🔑 ADMIN (Administrador)
   └── Acceso total: CRUD + gestión de usuarios + cambiar roles
   
✏️ EDITOR
   └── Puede crear y editar registros
   └── NO puede eliminar registros
   └── NO puede gestionar usuarios
   
👁️ VIEWER (Visualizador)
   └── Solo puede ver el listado y detalle de registros
   └── Sin acceso a crear, editar o eliminar
```

> **Nota:** El primer usuario registrado en el sistema obtiene automáticamente el rol de **Administrador**. Los demás usuarios comienzan como **Visualizador** y pueden ser promovidos por un admin.

---

## 🔍 Validaciones con Expresiones Regulares

Todos los campos de entrada son validados tanto en el **backend (Python)** como en el **frontend (JavaScript)**:

| Campo | Expresión Regular | Descripción |
|---|---|---|
| `username` | `^[a-zA-Z0-9_]{4,20}$` | 4-20 chars, alfanumérico + guión bajo |
| `password` | `^(?=.*[A-Z])(?=.*\d).{8,}$` | 8+ chars, 1 mayúscula, 1 número |
| `first_name` / `last_name` | `^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-]{2,50}$` | Solo letras y espacios |
| `email` | `^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$` | Formato email estándar |
| `phone` | `^\+?[\d\s\-\(\)]{7,15}$` | 7-15 dígitos, permite +, espacios, guiones |
| `address` | `^[a-zA-Z0-9áéíóú...\s\.\,\#\-]{5,100}$` | Dirección sin caracteres peligrosos |
| `zip_code` | `^\d{3,10}$` | Solo numérico |
| `city` / `state` | `^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-]{2,50}$` | Solo letras y espacios |

### 🛡️ Seguridad en Campos Críticos

En el campo `password`, se bloquean explícitamente los caracteres especiales peligrosos:
```
< > & " ' ` ; \
```
Esto previene ataques **XSS** (Cross-Site Scripting) e inyecciones en el almacenamiento de contraseñas.

---

## 📦 Instalación Paso a Paso

### Prerrequisitos
- Python 3.11+
- XAMPP con MySQL activo
- Git

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/proyectoDj3147220.git
cd proyectoDj3147220
```

### 2. Crear entorno virtual

```bash
python -m venv env
# Windows:
env\Scripts\activate
# Linux/Mac:
source env/bin/activate
```

### 3. Instalar dependencias

```bash
pip install django==5.0 pymysql
```

### 4. Configurar la base de datos en XAMPP

1. Abrir phpMyAdmin: `http://localhost/phpmyadmin`
2. Crear base de datos llamada `clientes` (charset: utf8mb4)
3. Verificar que el usuario `root` sin contraseña tiene acceso

### 5. Aplicar migraciones

```bash
cd dcrm
python manage.py makemigrations
python manage.py migrate
```

### 6. Crear superusuario (opcional)

```bash
python manage.py createsuperuser
```

### 7. Ejecutar el servidor

```bash
python manage.py runserver
```

Abrir en el navegador: **http://127.0.0.1:8000**

> **Nota Bootstrap Local:** Los archivos de Bootstrap 5.3 ya están incluidos en `website/static/css/` y `website/static/js/`. No se requiere conexión a internet para cargar estilos.

---

## 📁 Estructura del Proyecto

```
proyectoDj3147220/
│
├── dcrm/                          # Proyecto Django principal
│   ├── dcrm/                      # Configuración del proyecto
│   │   ├── settings.py            # Configuración global
│   │   ├── urls.py                # URLs principales
│   │   └── wsgi.py                # WSGI application
│   │
│   ├── website/                   # Aplicación principal
│   │   ├── migrations/            # Migraciones de base de datos
│   │   ├── static/                # Archivos estáticos LOCALES
│   │   │   ├── css/
│   │   │   │   ├── bootstrap.min.css      # Bootstrap 5.3 LOCAL
│   │   │   │   ├── bootstrap-icons.min.css # Icons LOCAL
│   │   │   │   └── custom.css             # Estilos premium
│   │   │   ├── js/
│   │   │   │   ├── bootstrap.bundle.min.js # Bootstrap JS LOCAL
│   │   │   │   └── spa.js                 # Navegación SPA
│   │   │   └── fonts/
│   │   │       └── bootstrap-icons/       # Fuentes de iconos
│   │   │
│   │   ├── templates/             # Plantillas HTML
│   │   │   ├── base.html          # Plantilla base (herencia)
│   │   │   ├── navbar.html        # Barra de navegación
│   │   │   ├── home.html          # Dashboard / Login
│   │   │   ├── record.html        # Detalle de registro
│   │   │   ├── add_record.html    # Formulario agregar
│   │   │   ├── update_record.html # Formulario actualizar
│   │   │   ├── register.html      # Registro de usuario
│   │   │   ├── manage_users.html  # Gestión de usuarios (admin)
│   │   │   └── change_role.html   # Cambiar rol (admin)
│   │   │
│   │   ├── models.py              # Modelos: Record, UserProfile
│   │   ├── views.py               # Vistas/Controladores
│   │   ├── forms.py               # Formularios con validaciones
│   │   ├── urls.py                # URLs de la aplicación
│   │   ├── decorators.py          # Decoradores de roles
│   │   └── admin.py               # Panel de administración
│   │
│   └── manage.py                  # CLI de Django
│
├── docs/
│   └── diagrams.md                # Diagramas PlantUML
├── requirements.txt               # Dependencias del proyecto
└── README.md                      # Este archivo
```

---

## 🎨 Patrones de Diseño Implementados

### 1. 🏗️ MVC (Model-View-Controller)
**Dónde:** Arquitectura completa de Django.
- **Model:** `models.py` → `Record`, `UserProfile`
- **View (Template):** archivos `.html` en `templates/`
- **Controller (View Django):** `views.py`

Django llama "View" a lo que en MVC clásico es el Controller, y "Template" a lo que es la View.

---

### 2. 🔄 Template Method
**Dónde:** `forms.py` con `UserCreationForm` y `ModelForm`.

Django define una plantilla de procesamiento de formularios. Los métodos `clean_<field>()` son "ganchos" (hooks) que las subclases sobreescriben para personalizar la validación:

```python
class SignUpForm(UserCreationForm):
    def clean_username(self):  # Gancho sobreescrito
        # Validación personalizada con regex
        ...
    def clean_password1(self):  # Gancho sobreescrito
        # Bloquear caracteres peligrosos
        ...
```

---

### 3. 🎭 Decorator (Decorador)
**Dónde:** `decorators.py` + aplicado en `views.py`.

Los decoradores añaden comportamiento (verificación de autenticación y roles) a las funciones de vista sin modificar su lógica interna:

```python
@role_required('admin')
def delete_record(request, pk):
    # Esta vista ya tiene verificación de rol
    # sin necesidad de código extra aquí
    ...
```

---

### 4. 🏭 Factory Method
**Dónde:** `decorators.py` → función `role_required(*roles)`.

`role_required` es una fábrica de decoradores: recibe los roles permitidos y **produce** un decorador específico:

```python
def role_required(*roles):          # Fábrica
    def decorator(view_func):       # Producto
        def wrapper(request, *args, **kwargs):
            # Lógica de verificación
            ...
        return wrapper
    return decorator
```

---

### 5. 👁️ Observer (Observador)
**Dónde:** `models.py` con señales de Django (`post_save`).

Las señales implementan el patrón Observer: cuando se crea un User (evento), las funciones conectadas (observadores) reaccionan automáticamente:

```python
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance, role=role)
```

---

### 6. 📝 ModelForm (DRY — Don't Repeat Yourself)
**Dónde:** `forms.py` → `AddRecordForm`.

Django inspecciona el modelo `Record` y genera automáticamente todos los campos del formulario, sus tipos y validadores, sin duplicar código:

```python
class AddRecordForm(forms.ModelForm):
    class Meta:
        model = Record
        fields = ['first_name', 'last_name', 'email', ...]
        # Django genera los campos automáticamente
```

---

### 7. 🎯 Front Controller
**Dónde:** `dcrm/urls.py` + `website/urls.py`.

Toda petición HTTP pasa primero por el sistema de URLs de Django, que actúa como controlador frontal distribuyendo a la vista correcta.

---

### 8. 🔑 Active Record
**Dónde:** `models.py` → clase `Record`.

Cada instancia del modelo encapsula tanto los datos como las operaciones de base de datos (`save()`, `delete()`, `objects.all()`), siguiendo el patrón Active Record de Django ORM.

---

## 🔒 Seguridad

El proyecto implementa múltiples capas de seguridad:

| Medida | Configuración | Descripción |
|---|---|---|
| **CSRF Protection** | `CsrfViewMiddleware` | Token en cada formulario POST |
| **XSS Protection** | `SECURE_BROWSER_XSS_FILTER` | Cabecera de protección XSS |
| **Clickjacking** | `X_FRAME_OPTIONS = SAMEORIGIN` | Evita iframes maliciosos |
| **MIME Sniffing** | `SECURE_CONTENT_TYPE_NOSNIFF` | Previene MIME type sniffing |
| **Sesión segura** | `SESSION_COOKIE_HTTPONLY` | Cookie no accesible por JS |
| **Regex en username** | `^[a-zA-Z0-9_]{4,20}$` | Solo caracteres seguros |
| **Filtro en password** | Regex + blacklist | Bloquea `< > & " ' \` ; \` |
| **SQL Mode** | `STRICT_TRANS_TABLES` | MySQL en modo estricto |
| **Roles granulares** | Decoradores personalizados | Acceso mínimo por función |

---

## 📊 Diagramas UML

Ver archivo: [`docs/diagrams.md`](docs/diagrams.md)

---

## 👨‍💻 Autores

Proyecto desarrollado para el entregable final del curso de **Programación Web con Django**.

---

## 📄 Licencia

Uso académico. Todos los derechos reservados.
