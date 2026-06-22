# 📊 Diagramas UML — Django CRM

Diagramas en formato **PlantUML** (`@startuml`) del sistema Django CRM.

---

## 1. Diagrama de Casos de Uso

```plantuml
@startuml casos_de_uso
!theme cerulean-outline

title Sistema Django CRM — Casos de Uso

left to right direction

actor "Administrador\n(Admin)" as Admin #6366f1
actor "Editor" as Editor #10b981
actor "Visualizador\n(Viewer)" as Viewer #06b6d4

rectangle "Sistema Django CRM" {

  package "Autenticación" {
    usecase "Iniciar Sesión"   as UC_Login
    usecase "Cerrar Sesión"    as UC_Logout
    usecase "Registrarse"      as UC_Register
  }

  package "Gestión de Registros" {
    usecase "Ver listado\nde clientes"      as UC_List
    usecase "Ver detalle\nde cliente"       as UC_View
    usecase "Agregar\nregistro"             as UC_Create
    usecase "Actualizar\nregistro"          as UC_Update
    usecase "Eliminar\nregistro"            as UC_Delete
  }

  package "Administración de Usuarios" {
    usecase "Ver usuarios\ndel sistema"     as UC_ManageUsers
    usecase "Cambiar rol\nde usuario"       as UC_ChangeRole
  }
}

' Viewer
Viewer --> UC_Login
Viewer --> UC_Logout
Viewer --> UC_List
Viewer --> UC_View

' Editor hereda de Viewer
Editor --> UC_Login
Editor --> UC_Logout
Editor --> UC_List
Editor --> UC_View
Editor --> UC_Create
Editor --> UC_Update

' Admin hereda de Editor + acciones extra
Admin --> UC_Login
Admin --> UC_Logout
Admin --> UC_List
Admin --> UC_View
Admin --> UC_Create
Admin --> UC_Update
Admin --> UC_Delete
Admin --> UC_ManageUsers
Admin --> UC_ChangeRole
Admin --> UC_Register

note right of UC_Delete
  Solo el Administrador
  puede eliminar registros.
end note

note right of UC_ChangeRole
  El Admin no puede
  cambiar su propio rol.
end note

@enduml
```

---

## 2. Diagrama de Clases

```plantuml
@startuml clases
!theme cerulean-outline

title Django CRM — Diagrama de Clases

package "django.contrib.auth" {
  class User {
    +id: BigAutoField
    +username: CharField
    +password: CharField
    +email: EmailField
    +first_name: CharField
    +last_name: CharField
    +is_active: BooleanField
    +is_staff: BooleanField
    +date_joined: DateTimeField
    +authenticate()
    +login()
    +logout()
  }
}

package "website.models" {
  class Record {
    +id: BigAutoField [PK]
    +created_at: DateTimeField [auto]
    +first_name: CharField(50)
    +last_name: CharField(50)
    +email: CharField(100)
    +phone: CharField(15)
    +address: CharField(100)
    +city: CharField(50)
    +state: CharField(50)
    +zip_code: CharField(20)
    +__str__(): str
  }

  class UserProfile {
    +id: BigAutoField [PK]
    +role: CharField [admin|editor|viewer]
    +created_at: DateTimeField [auto]
    +is_admin(): bool
    +is_editor(): bool
    +is_viewer(): bool
    +get_role_display(): str
  }
}

package "website.forms" {
  class SignUpForm {
    +email: EmailField
    +first_name: CharField
    +last_name: CharField
    +clean_username(): str
    +clean_first_name(): str
    +clean_last_name(): str
    +clean_email(): str
    +clean_password1(): str
  }

  class AddRecordForm {
    +Meta.model = Record
    +Meta.fields = [...]
    +clean_first_name(): str
    +clean_last_name(): str
    +clean_email(): str
    +clean_phone(): str
    +clean_address(): str
    +clean_city(): str
    +clean_state(): str
    +clean_zip_code(): str
  }

  class UserRoleForm {
    +Meta.model = UserProfile
    +Meta.fields = [role]
  }
}

package "website.decorators" {
  class login_required_custom <<decorator>> {
    +__call__(view_func)
  }
  class role_required <<factory-decorator>> {
    -roles: tuple
    +__call__(view_func)
    +wrapper(request, *args, **kwargs)
  }
}

' Relaciones
User "1" -- "1" UserProfile : tiene >
UserProfile ..> User : OneToOneField

SignUpForm ..|> UserCreationForm : hereda
AddRecordForm ..|> ModelForm : hereda
UserRoleForm ..|> ModelForm : hereda

AddRecordForm --> Record : genera campos de >
UserRoleForm --> UserProfile : genera campos de >

note bottom of UserProfile
  Señal post_save:
  Se crea automáticamente
  al crear un User nuevo.
  (Patrón Observer)
end note

note bottom of role_required
  Patrón: Factory Method
  Produce decoradores
  parametrizados por rol.
end note

@enduml
```

---

## 3. Diagrama de Secuencia — Proceso de Login

```plantuml
@startuml secuencia_login
!theme cerulean-outline

title Secuencia de Login con Control de Roles

actor Usuario
participant "home.html\n(Template)" as Template
participant "views.py\nhome()" as View
participant "authenticate()\nDjango Auth" as Auth
participant "UserProfile\nModel" as Profile
participant "messages\nDjango" as Messages

Usuario -> Template : Ingresa username + password
Template -> View : POST / (formulario)

View -> View : Valida campos\n(no vacíos)
alt campos vacíos
  View -> Messages : error("Campos obligatorios")
  View -> Template : redirect('home')
end

View -> Auth : authenticate(username, password)
Auth --> View : user | None

alt Credenciales incorrectas
  View -> Messages : error("Credenciales inválidas")
  View -> Template : redirect('home')
else Autenticado OK
  View -> Auth : login(request, user)
  View -> Profile : user.profile.get_role_display()
  Profile --> View : "Administrador" | "Editor" | "Visualizador"
  View -> Messages : success("Bienvenido, [nombre]! Rol: [rol]")
  View -> Template : redirect('home') → Dashboard
end

@enduml
```

---

## 4. Diagrama de Secuencia — Eliminar Registro (Solo Admin)

```plantuml
@startuml secuencia_delete
!theme cerulean-outline

title Secuencia: Eliminar Registro (con Decorador @role_required)

actor Usuario
participant "Navbar\n(Template)" as Nav
participant "@role_required\n('admin')\ndecorators.py" as Decorator
participant "delete_record()\nviews.py" as View
participant "Record\nModel" as Model
participant "messages\nDjango" as Msgs

Usuario -> Nav : Clic en "Eliminar" (solo visible para Admin)
Nav -> Decorator : GET /delete_record/<pk>/

Decorator -> Decorator : ¿user.is_authenticated?
alt NO autenticado
  Decorator -> Msgs : error("Debes iniciar sesión")
  Decorator --> Usuario : redirect('home')
end

Decorator -> Decorator : ¿user.profile.role == 'admin'?
alt NO es admin
  Decorator -> Msgs : error("No tienes permisos. Se requiere: admin")
  Decorator --> Usuario : redirect('home')
else ES admin
  Decorator -> View : view_func(request, pk)
  View -> Model : get_object_or_404(Record, id=pk)
  Model --> View : record_instance
  View -> View : nombre = str(record)
  View -> Model : record.delete()
  View -> Msgs : success("Registro [nombre] eliminado")
  View --> Usuario : redirect('home')
end

@enduml
```

---

## 5. Diagrama de Arquitectura MVC de Django

```plantuml
@startuml arquitectura_mvc
!theme cerulean-outline

title Arquitectura MVC — Django CRM

package "Cliente (Navegador)" {
  component [spa.js\n(SPA Navigator)] as SPA
  component [Formularios HTML\n+ Validación JS] as Forms
}

package "Django — Capa de Presentación (View)" {
  component [urls.py\n(Front Controller)] as URLs
  component [views.py\n(Controllers)] as Views
  component [decorators.py\n(AOP / Middleware)] as Deco
  component [templates/*.html\n(Templates/View)] as Temps
}

package "Django — Capa de Lógica (Model)" {
  component [forms.py\n(ModelForm + Validation)] as Fms
  component [models.py\n(Active Record ORM)] as Models
}

database "MySQL\n(via XAMPP)" as DB {
  component [Tabla: website_record] as TRecord
  component [Tabla: website_userprofile] as TProfile
  component [Tabla: auth_user] as TUser
}

' Flujo de una petición
SPA --> URLs : HTTP Request\n(AJAX o normal)
URLs --> Deco : Intercepta y verifica rol
Deco --> Views : Delega a vista autorizada
Views --> Fms : Valida datos con regex
Views --> Models : Consulta / Modifica datos
Models --> DB : SQL ORM (QuerySet)
DB --> Models : Resultado
Models --> Views : Datos procesados
Views --> Temps : render(request, template, context)
Temps --> SPA : HTML Response

note bottom of Deco
  Patrón Decorator:
  @login_required_custom
  @role_required('admin')
end note

note bottom of Models
  Señales Django:
  post_save → auto-crear
  UserProfile (Observer)
end note

@enduml
```

---

## 6. Diagrama de Flujo — Registro de Usuario

```plantuml
@startuml flujo_registro
!theme cerulean-outline

title Flujo de Registro de Nuevo Usuario

start

:Usuario accede a /register/;

:Vista register_user()\nverifica si ya está autenticado;

if (¿Usuario ya autenticado?) then (sí)
  :redirect('home');
  stop
else (no)
  :Mostrar SignUpForm vacío;
endif

:Usuario llena el formulario;

:POST /register/;

:form = SignUpForm(request.POST);

:form.is_valid()?;

fork
  :clean_username()\nRegex: ^[a-zA-Z0-9_]{4,20}$;
fork again
  :clean_password1()\nRegex: (?=.*[A-Z])(?=.*\d).{8,};
fork again
  :clean_email()\nVerificar unicidad;
fork again
  :clean_first_name()\nSolo letras;
end fork

if (¿Todos los campos válidos?) then (no)
  :Mostrar errores en formulario;
  stop
else (sí)
  :form.save() → crea User;
  :Señal post_save se dispara;
  if (¿Es el primer usuario?) then (sí)
    :UserProfile.role = 'admin';
  else (no)
    :UserProfile.role = 'viewer';
  endif
  :authenticate() + login();
  :messages.success("Registro exitoso");
  :redirect('home') → Dashboard;
  stop
endif

@enduml
```

---

## Cómo visualizar los diagramas

Para renderizar los diagramas PlantUML:

1. **Online:** Pegar el código en [plantuml.com/plantuml/uml](https://plantuml.com/plantuml/uml)
2. **VS Code:** Instalar la extensión `PlantUML` de jebbs
3. **IntelliJ:** Plugin `PlantUML integration`
4. **CLI:** `java -jar plantuml.jar diagrams.md`
