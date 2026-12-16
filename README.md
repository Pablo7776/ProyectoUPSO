# Pedidos UPSO: Sistema de Pedidos de Comidas

Proyecto final de la asignatura **Proyecto Informático**.
**Tema 1: Sistema de Pedidos de Comidas.**

Es una aplicación web donde los **usuarios** ven el menú de distintos comercios, arman un pedido, lo pagan y siguen su estado. Los **comercios** (administradores) gestionan su menú y atienden los pedidos.

---

## Funcionalidades

### Usuario
- Registro, inicio de sesión y baja de la cuenta.
- Lista de comercios y **menú organizado por categorías**, con la calificación promedio de cada plato y las opiniones de otros usuarios.
- **Carrito** de compras, con elección del método de pago (tarjeta, efectivo u otro).
- **Seguimiento del pedido**: el estado se actualiza solo.
- **Modificar o cancelar** un pedido mientras está pendiente.
- **Pago con tarjeta** (simulado). El efectivo se cobra al entregar.
- **Notificaciones** cada vez que cambia el estado de un pedido.
- **Historial** de pedidos entregados y cancelados.
- **Calificar y comentar** los platos de los pedidos recibidos.

### Administrador (comercio)
- Registro del comercio e inicio de sesión.
- Gestión de **categorías** y **platos**: crear, editar y borrar.
- Lista de **pedidos de todos los usuarios**, con filtro por estado.
- **Cambio de estado** del pedido: pendiente → en preparación → enviado → entregado (o rechazado).

---

## Tecnologías

| Componente | Tecnología |
|---|---|
| Base de datos | MySQL / MariaDB (XAMPP) |
| Servidor (API RESTful) | Python 3 + Flask, `mysql-connector-python`, JWT (`PyJWT`), `flask-cors`, `python-dotenv` |
| Cliente web | HTML, CSS y JavaScript (`fetch`), sin frameworks |
| Pruebas de la API | Extensión **REST Client** de VS Code (archivos `.http` en `docs/`) |
| Control de versiones | Git + GitHub (ramas por funcionalidad y Pull Requests) |

```
 Navegador (HTML/CSS/JS)  ── JSON por HTTP ──►  API Flask  ── SQL ──►  MySQL
   http://localhost:8000      x-access-token    :5000                 :3306
```

---

## Instalación

### Requisitos
- [Python 3](https://www.python.org/downloads/)
- [Git](https://git-scm.com/)
- [XAMPP](https://www.apachefriends.org/) (MySQL/MariaDB y phpMyAdmin)
- Un navegador web. Para probar la API: VS Code con la extensión **REST Client**.

### 1. Clonar el repositorio y crear el entorno virtual

```bash
git clone https://github.com/Pablo7776/ProyectoUPSO
cd ProyectoUPSO
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r settings/requirements.txt
```

### 2. Crear la base de datos

Iniciar XAMPP (en Linux: `sudo /opt/lampp/lampp start`; en Windows: botón **Start** de MySQL en el Panel de Control) y abrir **http://localhost/phpmyadmin**.

En la pestaña **SQL** ejecutar, en este orden, el contenido de:

| Archivo | Qué hace |
|---|---|
| `settings/create_db.sql` | Crea la base `proyectoPedidosDeComidas` y sus tablas |
| `settings/create_user.sql` | Crea el usuario `pedidos_app` que usa la API |
| `settings/test_seeder.sql` | *(opcional)* Carga datos de demostración |

### 3. Crear el archivo `.env`

En la raíz del proyecto, crear `.env` con este contenido:

```
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=pedidos_app
DB_PASSWORD=12345678
DB_NAME=proyectoPedidosDeComidas
PORT=5000
HOST=localhost
SECRET_KEY=una_clave_larga_y_aleatoria
```

Para generar una `SECRET_KEY` segura:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

El `.env` está en `.gitignore`: las credenciales **no se suben** al repositorio.

---

## Ejecución

Se necesitan tres cosas funcionando: la base de datos, la API y el frontend.

```bash
# 1. Base de datos
#    Linux:   sudo /opt/lampp/lampp start
#    Windows: Panel de Control de XAMPP -> Start en MySQL

# 2. API (desde la raíz del proyecto, con el entorno virtual activado)
python main.py

# 3. Frontend (en otra terminal)
cd frontend
python3 -m http.server 8000        # Windows: py -m http.server 8000
```

En Linux, el script `./iniciar.sh` hace los tres pasos con un solo comando (se detiene con `Ctrl+C`).

### Direcciones

| Qué | Dirección |
|---|---|
| Sitio de los usuarios | http://localhost:8000/ |
| Panel de los comercios | http://localhost:8000/admin/ |
| API | http://localhost:5000/ (responde `{"message": "test ok"}`) |

El frontend se sirve con `http.server` y **no** con doble clic sobre los `.html`: algunos navegadores no comparten el `localStorage` entre archivos abiertos de forma local, y la sesión se perdería al cambiar de página.

### Cuentas de prueba (con `test_seeder.sql`)

Todas usan la contraseña **`1234`**.

| Email | Rol | Datos cargados |
|---|---|---|
| `pablo@mail.com` | Usuario | Pedidos entregados y comentados |
| `maria@mail.com` | Usuario | Un pedido entregado y uno cancelado |
| `ana@comercio.com` | Administrador | Comercio **La Esquina** (entradas, platos principales y bebidas) |
| `luis@comercio.com` | Administrador | Comercio **Dulce Final** (postres y cafetería) |

---

## Estructura del proyecto

```
ProyectoUPSO/
├── main.py                  # Punto de entrada: inicia Flask
├── iniciar.sh               # Levanta todo el sistema (Linux)
├── api/
│   ├── __init__.py          # Crea la app Flask, CORS, SECRET_KEY y registra las rutas
│   ├── db/db_config.py      # Conexión a MySQL (lee el .env)
│   ├── models/              # Clases con la lógica y el acceso a la base (una por recurso)
│   │   ├── user.py  administrador.py  comercio.py
│   │   ├── categoria.py  plato.py
│   │   ├── pedido.py        # Pedidos, estados, pagos e historial
│   │   ├── comentario.py  notificacion.py
│   ├── routes/              # Endpoints de la API (uno por recurso)
│   └── utils/
│       ├── security.py      # Decorador token_requerido (JWT + rol)
│       └── errores.py       # respuesta_error: excepción -> código HTTP
├── frontend/
│   ├── index.html           # Redirige a la lista de comercios
│   ├── common/              # common.js (fetch con token, sesión) y estilos.css (responsive)
│   ├── user/                # Páginas del usuario
│   └── admin/               # Panel del comercio
├── settings/                # Scripts SQL y requirements.txt
└── docs/                    # Documentación y pruebas de la API (.http)
```

**Organización del backend** (la de la cátedra): cada recurso tiene un **modelo** en `models/`, que es una clase con los métodos que operan sobre la base, y un archivo de **rutas** en `routes/`, que define los endpoints y llama al modelo.

---

## Documentación

| Documento | Contenido |
|---|---|
| [docs/API.md](docs/API.md) | Referencia de todos los endpoints de la API |
| [docs/diagramas.md](docs/diagramas.md) | Diagramas UML: casos de uso, clases, base de datos, estados y secuencia |
| [docs/desarrollo.md](docs/desarrollo.md) | Etapas del desarrollo y decisiones de diseño |
| `docs/*.http` | Pruebas de la API para REST Client, por recurso |

### Probar la API

Con la extensión **REST Client** de VS Code, abrir cualquier archivo `.http` de `docs/` y hacer clic en **Send Request** sobre cada petición. Las rutas protegidas necesitan la cabecera `x-access-token` con el token que devuelve el login. Los archivos ya incluyen peticiones de login con nombre (`# @name`) para reutilizar el token.