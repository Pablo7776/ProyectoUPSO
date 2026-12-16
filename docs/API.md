# Referencia de la API

URL base: `http://localhost:5000`. Todas las peticiones y respuestas usan **JSON**.

## Autenticación

1. **Login** con *Basic Auth*: cabecera `Authorization: Basic base64(email:contraseña)`. La respuesta trae un **token JWT** que vence a los 60 minutos.
2. Las rutas protegidas reciben el token en la cabecera **`x-access-token`**.

El token lleva el id de la cuenta y su **rol** (`usuario` o `administrador`). El decorador `token_requerido(rol)` comprueba que el token sea válido, que tenga el rol de la ruta y que el id de la URL sea el de la cuenta logueada.

| Columna "Acceso" | Significado |
|---|---|
| Público | No necesita token |
| Usuario | Token de usuario, y el `id_usuario` de la URL debe ser el suyo |
| Admin | Token de administrador, y el `id_administrador` de la URL debe ser el suyo |

## Códigos de respuesta

| Código | Cuándo |
|---|---|
| 200 OK | Consulta o modificación correcta |
| 201 Created | Recurso creado (registro, pedido, plato, comentario...) |
| 400 Bad Request | Datos inválidos (falta un campo, tipo incorrecto, tarjeta vencida...) |
| 401 Unauthorized | Falta el token, es inválido o venció; o credenciales incorrectas |
| 403 Forbidden | El token no tiene permiso (otro rol, otra cuenta, calificar un plato no recibido) |
| 404 Not Found | El recurso no existe o no pertenece a la cuenta |
| 409 Conflict | La acción no es posible en el estado actual (cancelar un pedido en preparación, pagar dos veces...) |
| 500 Internal Server Error | Falla del servidor (por ejemplo, la base de datos no responde) |

Los errores siempre devuelven `{"message": "descripción del error"}`.

---

## Usuarios

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/registerUsuario` | Público | Registra un usuario |
| POST | `/loginUsuario` | Basic Auth | Devuelve el token |
| PUT | `/desactivarUsuario` | Basic Auth | Baja lógica de la cuenta |

Registro:
```json
{"nombre": "Pablo", "email": "pablo@mail.com", "direccion": "Mitre 100", "contrasena": "1234"}
```
Respuesta del login:
```json
{"token": "eyJ...", "id_usuario": 1, "nombre": "Pablo", "email": "pablo@mail.com", "direccion": "Mitre 100"}
```

## Administradores (comercios)

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/registerAdministrador` | Público | Registra un comercio |
| POST | `/loginAdministrador` | Basic Auth | Devuelve el token |
| PUT | `/desactivarAdministrador` | Basic Auth | Baja lógica del comercio |
| GET | `/mostrarComercios` | Público | Lista de comercios activos |

Registro:
```json
{"nombre": "Ana", "email": "ana@comercio.com", "contrasena": "1234",
 "nombre_del_comercio": "La Esquina", "direccion": "San Martín 50",
 "descripcion": "Comida casera", "imagen": ""}
```

## Menú

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/comercios/{id_administrador}/menu` | Público | Menú del comercio agrupado por categoría |
| GET | `/platos/platosdeladministrador:{id_administrador}` | Público | Platos del comercio (sin agrupar) |

Respuesta del menú:
```json
{
  "id_administrador": 1, "nombre_del_comercio": "La Esquina", "direccion": "San Martín 50",
  "categorias": [
    {"id_categoria": 2, "nombre": "Platos Principales",
     "platos": [{"id": 3, "nombre": "Milanesa con papas", "precio": 4500.0, "calificacion_promedio": 4.5}]}
  ]
}
```

## Categorías (panel del comercio)

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/nuevaCategoria/administrador:{id}` | Admin | Crea una categoría. Body: `{"nombre": "Postres", "activo": true}` |
| GET | `/mostrarCategorias/administrador:{id}` | Admin | Categorías del comercio |
| GET | `/categoriaId/categoria:{id_cat}/administrador:{id}` | Admin | Una categoría |
| PUT | `/actualizarCategoria/categoria:{id_cat}/administrador:{id}` | Admin | Renombra. Body: `{"nombre": "...", "activo": true}` |
| PUT | `/borrarCategoria/categoria:{id_cat}/administrador:{id}` | Admin | Baja lógica |

## Platos (panel del comercio)

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/nuevoPlato/administrador:{id}` | Admin | Crea un plato |
| GET | `/platos/administrador:{id}` | Admin | Platos del comercio |
| GET | `/plato/plato:{id_plato}/administrador:{id}` | Admin | Un plato |
| PUT | `/actualizarPlato/plato:{id_plato}/administrador:{id}` | Admin | Modifica un plato |
| PUT | `/borrarPlato/plato:{id_plato}/administrador:{id}` | Admin | Baja lógica |

Body para crear o modificar:
```json
{"nombre": "Milanesa", "descripcion": "Con papas", "precio": 4500, "id_categoria": 2,
 "imagen": null, "calificacion_promedio": null}
```

## Pedidos del usuario

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/pedidos/{id_usuario}` | Usuario | Crea un pedido |
| GET | `/pedidos/{id_usuario}` | Usuario | Todos sus pedidos |
| GET | `/pedidos/{id_usuario}/{id_pedido}` | Usuario | Un pedido (para ver su estado) |
| PUT | `/pedidos/{id_usuario}/{id_pedido}` | Usuario | Modifica platos y método de pago (solo si está **pendiente** y **no pagado**) |
| PUT | `/pedidos/{id_usuario}/{id_pedido}/cancelar` | Usuario | Cancela (solo si está **pendiente**) |
| PUT | `/pedidos/{id_usuario}/{id_pedido}/pagar` | Usuario | Paga con tarjeta (simulado) |
| GET | `/pedidos/{id_usuario}/historial` | Usuario | Pedidos entregados y cancelados |

Crear o modificar un pedido (el precio lo calcula el servidor):
```json
{"metodo_pago": "tarjeta", "platos": [{"id_plato": 3, "cantidad": 2}, {"id_plato": 6, "cantidad": 1}]}
```
Pagar (los datos de la tarjeta se validan y no se guardan):
```json
{"numero_tarjeta": "4111 1111 1111 1111", "vencimiento": "12/28", "cvv": "123"}
```
Formato de un pedido (lo devuelven todas las rutas de pedidos):
```json
{
  "id_pedido": 5, "id_usuario": 1, "nombre_usuario": "Pablo", "direccion_entrega": "Mitre 100",
  "id_administrador": 1, "nombre_comercio": "La Esquina",
  "fecha_hora": "2026-12-16 10:30:00", "estado": "pendiente",
  "precio_total": 10500.0, "metodo_pago": "tarjeta", "pagado": false, "fecha_pago": null,
  "platos": [{"id_plato": 3, "nombre": "Milanesa con papas", "cantidad": 2, "subtotal": 9000.0}]
}
```

Reglas:
- Todos los platos deben existir, estar activos y ser **del mismo comercio**.
- Los pedidos en **efectivo** u **otro** se pagan al recibirlos: quedan como pagados cuando el comercio los marca como entregados.

## Pedidos del comercio

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/administradores/{id}/pedidos` | Admin | Pedidos de todos los usuarios al comercio. Filtro opcional: `?estado=pendiente` |
| PUT | `/administradores/{id}/pedidos/{id_pedido}/estado` | Admin | Cambia el estado. Body: `{"estado": "en preparación"}` |

Transiciones permitidas (cualquier otra responde **409**):

| Estado actual | Puede pasar a |
|---|---|
| pendiente | en preparación, cancelado |
| en preparación | enviado |
| enviado | entregado |
| entregado / cancelado | (estado final) |

Cada cambio de estado crea una **notificación** para el usuario.

## Comentarios y calificaciones

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/platos/{id_plato}/comentarios` | Usuario | Califica un plato. Body: `{"calificacion": 5, "comentario": "Muy rica"}` |
| GET | `/platos/{id_plato}/comentarios` | Público | Comentarios del plato |

Reglas: la calificación va de 1 a 5; solo se califican platos de pedidos **entregados** del usuario (si no, 403), y una sola vez por plato (si no, 409). El autor se toma del token, no del body.

## Notificaciones

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/notificaciones/{id_usuario}` | Usuario | Notificaciones. `?no_leidas=1` devuelve solo las nuevas |
| PUT | `/notificaciones/{id_usuario}/leidas` | Usuario | Marca todas como leídas |

El frontend consulta las notificaciones nuevas cada 10 segundos (*polling*).
