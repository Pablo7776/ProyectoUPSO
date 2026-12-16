# Etapas del desarrollo

Este documento resume cómo se construyó el sistema, las decisiones de diseño y cómo se probó cada parte. El historial completo está en los commits y Pull Requests del repositorio.

## Metodología

- **Una rama por funcionalidad** (`feature/pedidos`, `feature/token`, `frontend-usuario`...), creada desde `dev`.
- **Desarrollo en piezas chicas:** cada pieza resuelve un problema concreto, se prueba y se guarda en su propio commit con un mensaje descriptivo.
- **Pull Request** de cada rama a `dev` al terminar la funcionalidad, y de `dev` a `main` para la entrega.
- **Pruebas de la API** con la extensión REST Client: un archivo `.http` por recurso en `docs/`, con los casos correctos y los de error.
- **Pruebas del frontend** recorriendo cada flujo en el navegador, en tamaño de PC y de celular.

---

## Etapa 1: análisis y puesta en marcha

- Lectura del enunciado (tema 1: Sistema de Pedidos de Comidas) y del código inicial, basado en la plantilla de la cátedra (Flask + `mysql-connector-python`, carpetas `models/` y `routes/`).
- Configuración del entorno: Python con entorno virtual, XAMPP (MariaDB y phpMyAdmin), archivo `.env` y usuario propio para la base de datos.
- **Diagnóstico:** el backend tenía registro, login, categorías, platos y una versión inicial de pedidos; el frontend del administrador no funcionaba por errores de sintaxis, y faltaban varias funcionalidades del enunciado.

## Etapa 2: diseño de la base de datos

- Modelo con 8 tablas (ver el [diagrama](diagramas.md#3-modelo-de-la-base-de-datos)).
- **Sistema con varios comercios:** cada administrador es un comercio con sus propias categorías y platos. Se agregó `id_administrador` a `Pedidos` para saber a qué comercio va cada pedido.
- **Borrado lógico** (`activo`) para no perder el historial.
- Se agregaron después: `pagado` y `fecha_pago` en `Pedidos`, y la tabla `Notificaciones`.

## Etapa 3: backend (API RESTful)

| Bloque | Qué se hizo |
|---|---|
| **Pedidos** | Rutas REST (`/pedidos/{id_usuario}`...); creación en **una transacción** (todo o nada); validación de datos; total calculado en el servidor; modificar y cancelar solo si está pendiente; historial |
| **Estados** | **Máquina de estados** con el diccionario `TRANSICIONES` (pendiente → en preparación → enviado → entregado, o cancelado) |
| **Usuarios y comercios** | No devolver nunca la contraseña (ni su hash); baja con verificación de contraseña; login solo de cuentas activas; listas vacías como `[]` |
| **Menú** | Endpoint público con los platos agrupados por categoría y la calificación promedio |
| **Comentarios** | Calificación de 1 a 5, solo sobre platos de pedidos entregados y una vez por plato; actualiza el promedio en la misma transacción |
| **Pagos** | Pago con tarjeta simulado (se valida número, vencimiento y CVV, y no se guardan); el efectivo se marca pagado al entregar; un pedido pagado no se puede modificar |
| **Notificaciones** | Se crean al cambiar el estado de un pedido; consulta de no leídas y marcado como leídas |
| **Seguridad (JWT)** | El token incluye el **rol**; el decorador `token_requerido(rol)` verifica token, rol y que el id de la URL sea el de la cuenta; la `SECRET_KEY` se lee del `.env` |

**Errores corregidos del código inicial:** consultas que leían columnas por posición con `SELECT *` y devolvían datos corridos (en algunos casos, la contraseña encriptada); un `validate` que solo revisaba el primer campo; un error de índices en el promedio de calificaciones; cancelar con la condición invertida; métodos que no cerraban la conexión.

**Criterio de códigos HTTP:** 400 datos inválidos, 401 sin autenticación, 403 sin permiso, 404 no existe, 409 conflicto de estado, 500 falla del servidor. Se centralizó en `api/utils/errores.py`.

## Etapa 4: frontend

- **Base común** (`frontend/common/`): `common.js`, con la función `api()` que agrega el token a cada petición y maneja la sesión vencida; `escapeHTML()` para evitar XSS; y **un solo `estilos.css`** responsive (grid, flexbox y `@media` para celular).
- **Sitio del usuario:** registro y login, lista de comercios, menú con carrito (guardado en `localStorage`), seguimiento del pedido con actualización automática, modificar, cancelar y pagar, historial con calificación, y la campanita de notificaciones (*polling* cada 10 segundos).
- **Panel del comercio:** login y registro, categorías, platos (un formulario que crea y edita) y pedidos con botones según el estado.
- **Validaciones en el cliente** antes de llamar a la API: campos obligatorios, formato de email, contraseñas iguales, precios positivos y cantidades válidas. La API valida igual.
- Se reemplazó el frontend anterior, que tenía errores de sintaxis y rutas que no coincidían con la API.

## Etapa 5: documentación

- `README.md`: instalación, ejecución y cuentas de prueba.
- `docs/API.md`: referencia de endpoints.
- `docs/diagramas.md`: diagramas UML.
- `settings/test_seeder.sql`: datos de demostración con contraseñas hasheadas.

---

## Mejoras posibles

- Notificaciones en tiempo real con **WebSockets** en lugar de *polling*.
- Integración con una **pasarela de pago** real, y reintegro al cancelar un pedido pagado.
- Llevar las rutas de categorías y platos al mismo estilo REST que pedidos (`/administradores/{id}/platos`).
- Imágenes de los platos y comercios.
- Calificación de los comercios, además de los platos.
- Despliegue en un servidor con HTTPS.
