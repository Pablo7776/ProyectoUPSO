# Diagramas UML

Los diagramas están escritos en **Mermaid**: GitHub los dibuja automáticamente al abrir este archivo. En VS Code se ven con la vista previa (**Ctrl+Shift+V**) y la extensión *Markdown Preview Mermaid Support*.

1. [Casos de uso](#1-casos-de-uso)
2. [Clases](#2-diagrama-de-clases)
3. [Base de datos](#3-modelo-de-la-base-de-datos)
4. [Estados del pedido](#4-diagrama-de-estados-del-pedido)
5. [Secuencia: hacer un pedido](#5-secuencia-hacer-un-pedido)
6. [Secuencia: cambio de estado y notificación](#6-secuencia-cambio-de-estado-y-notificación)
7. [Arquitectura](#7-arquitectura-del-sistema)

---

## 1. Casos de uso

Mermaid no tiene un diagrama de casos de uso propio, así que se representa con un diagrama de flujo: los actores a los costados y los casos de uso en el centro.

```mermaid
flowchart LR
    V(["👤 Visitante"])
    U(["👤 Usuario"])
    A(["🏪 Administrador<br/>(comercio)"])

    subgraph Sistema["Sistema de Pedidos de Comidas"]
        CU1(["Ver comercios y menú"])
        CU2(["Ver calificaciones y comentarios"])
        CU3(["Registrarse / iniciar sesión"])
        CU4(["Armar carrito y hacer pedido"])
        CU5(["Seguir el estado del pedido"])
        CU6(["Modificar o cancelar pedido"])
        CU7(["Pagar con tarjeta"])
        CU8(["Recibir notificaciones"])
        CU9(["Ver historial"])
        CU10(["Calificar y comentar platos"])
        CU11(["Gestionar categorías"])
        CU12(["Gestionar platos"])
        CU13(["Ver pedidos del comercio"])
        CU14(["Cambiar estado del pedido"])
    end

    V --- CU1
    V --- CU2
    V --- CU3
    U --- CU4
    U --- CU5
    U --- CU6
    U --- CU7
    U --- CU8
    U --- CU9
    U --- CU10
    A --- CU3
    A --- CU11
    A --- CU12
    A --- CU13
    A --- CU14
    CU14 -. "«include»" .-> CU8
```

El **Usuario** también puede hacer todo lo del **Visitante**. Cambiar el estado de un pedido *incluye* generar una notificación para el usuario.

---

## 2. Diagrama de clases

Cada clase de `api/models/` representa un recurso. Los métodos de clase (`@classmethod`) acceden a la base de datos; los objetos se crean a partir de una fila de la tabla y se convierten a JSON con `to_json()`.

```mermaid
classDiagram
    direction LR

    class User {
        -int _id_usuario
        -str _nombre
        -str _email
        -str _direccion
        +validate(data) bool
        +to_json() dict
        +registerUsuario(data)$
        +userLogin(auth)$
        +dar_de_baja(auth)$
    }

    class Administrador {
        -int _id_administrador
        -str _nombre
        -str _email
        -str _nombre_del_comercio
        -str _direccion
        +validate(data) bool
        +to_json() dict
        +registerAdministrador(data)$
        +login_administrador(auth)$
        +dar_de_baja(auth)$
    }

    class Comercio {
        -int _id_administrador
        -str _nombre_del_comercio
        -str _descripcion
        -str _direccion
        +to_json() dict
        +get_all_comercios()$
    }

    class Categoria {
        -int _id
        -str _nombre
        -int _id_administrador
        +to_json() dict
        +create_categoria(data, id_admin)$
        +get_all_categoria(id_admin)$
        +update_categoria(id, id_admin, data)$
        +delete_categoria(id, id_admin)$
    }

    class Plato {
        -int _id
        -str _nombre
        -float _precio
        -int _id_categoria
        -float _suma_calificaciones
        -int _cantidad_de_votantes
        +to_json() dict
        +create_plato(data, id_admin)$
        +get_all_platos(id_admin)$
        +update_plato(id, id_admin, data)$
        +delete_plato(id, id_admin)$
        +get_menu(id_admin)$
    }

    class Pedido {
        +METODOS_PAGO$
        +ESTADOS$
        +TRANSICIONES$
        -int _id
        -str _estado
        -float _precio_total
        -str _metodo_pago
        -bool _pagado
        -list _platos
        +validate(data) str
        +to_json() dict
        +create_pedido(data, id_usuario)$
        +get_all_pedidos(id_usuario)$
        +get_pedido(id_usuario, id_pedido)$
        +update_pedido(id_usuario, id_pedido, data)$
        +cancel_pedido(id_usuario, id_pedido)$
        +pagar_pedido(id_usuario, id_pedido, data)$
        +get_historial(id_usuario)$
        +get_pedidos_administrador(id_admin, estado)$
        +cambiar_estado(id_admin, id_pedido, data)$
    }

    class Comentario {
        +validate(data) str
        +create_comentario(id_plato, data)$
        +get_comentarios_plato(id_plato)$
    }

    class Notificacion {
        +get_notificaciones(id_usuario, solo_no_leidas)$
        +marcar_leidas(id_usuario)$
    }

    Administrador "1" --> "*" Categoria : tiene
    Administrador "1" --> "*" Plato : ofrece
    Categoria "1" --> "*" Plato : agrupa
    User "1" --> "*" Pedido : hace
    Administrador "1" --> "*" Pedido : recibe
    Pedido "*" --> "*" Plato : contiene
    User "1" --> "*" Comentario : escribe
    Plato "1" --> "*" Comentario : recibe
    Pedido ..> Notificacion : genera al cambiar de estado
    Comercio ..> Administrador : vista pública de
```

`$` indica un método de clase o un atributo de clase (constante). Los atributos con `-` son privados por convención (`self._nombre`).

---

## 3. Modelo de la base de datos

```mermaid
erDiagram
    ADMINISTRADORES ||--o{ CATEGORIAS : tiene
    ADMINISTRADORES ||--o{ PLATOS : ofrece
    CATEGORIAS ||--o{ PLATOS : agrupa
    USUARIOS ||--o{ PEDIDOS : hace
    ADMINISTRADORES ||--o{ PEDIDOS : recibe
    PEDIDOS ||--|{ DETALLE_PEDIDO : contiene
    PLATOS ||--o{ DETALLE_PEDIDO : "aparece en"
    USUARIOS ||--o{ COMENTARIOS : escribe
    PLATOS ||--o{ COMENTARIOS : recibe
    USUARIOS ||--o{ NOTIFICACIONES : recibe
    PEDIDOS ||--o{ NOTIFICACIONES : origina

    ADMINISTRADORES {
        int id_administrador PK
        varchar nombre_del_comercio
        varchar direccion
        varchar nombre
        varchar email UK
        varchar contrasena "hash"
        boolean activo
    }
    USUARIOS {
        int id_usuario PK
        varchar nombre
        varchar email UK
        varchar direccion
        varchar contrasena "hash"
        boolean activo
    }
    CATEGORIAS {
        int id_categoria PK
        varchar nombre
        int id_administrador FK
        boolean activo
    }
    PLATOS {
        int id_plato PK
        varchar nombre
        text descripcion
        decimal precio
        int id_categoria FK
        int id_administrador FK
        decimal suma_calificaciones
        int cantidad_de_votantes
        boolean activo
    }
    PEDIDOS {
        int id_pedido PK
        int id_usuario FK
        int id_administrador FK
        datetime fecha_hora
        enum estado
        decimal precio_total
        enum metodo_pago
        boolean pagado
        datetime fecha_pago
    }
    DETALLE_PEDIDO {
        int id_detalle PK
        int id_pedido FK
        int id_plato FK
        int cantidad
        decimal subtotal
    }
    COMENTARIOS {
        int id_comentario PK
        int id_usuario FK
        int id_plato FK
        text comentario
        int calificacion "1 a 5"
        datetime fecha_hora
        boolean activo
    }
    NOTIFICACIONES {
        int id_notificacion PK
        int id_usuario FK
        int id_pedido FK
        varchar mensaje
        boolean leida
        datetime fecha_hora
    }
```

- **Detalle_Pedido** resuelve la relación *muchos a muchos* entre pedidos y platos, y guarda la cantidad y el subtotal de cada línea.
- **Borrado lógico:** las tablas con `activo` no borran filas; se marca `activo = 0` para no romper el historial.
- El **promedio de calificación** de un plato se calcula como `suma_calificaciones / cantidad_de_votantes`.

---

## 4. Diagrama de estados del pedido

Implementado en el diccionario `Pedido.TRANSICIONES`. Cualquier transición que no esté en el diagrama responde **409 Conflict**.

```mermaid
stateDiagram-v2
    [*] --> pendiente : el usuario confirma el pedido

    pendiente --> en_preparacion : el comercio lo acepta
    pendiente --> cancelado : el usuario lo cancela o el comercio lo rechaza
    en_preparacion --> enviado : sale el repartidor
    enviado --> entregado : se entrega (el efectivo queda cobrado)

    entregado --> [*]
    cancelado --> [*]

    en_preparacion : en preparación

    note right of pendiente
        Solo en este estado el usuario
        puede modificar o cancelar
    end note
    note right of entregado
        Habilita a calificar
        los platos del pedido
    end note
```

---

## 5. Secuencia: hacer un pedido

```mermaid
sequenceDiagram
    actor U as Usuario
    participant F as Frontend<br/>(carrito.js)
    participant R as API<br/>(routes/pedido.py)
    participant S as token_requerido
    participant M as Pedido<br/>(models/pedido.py)
    participant DB as MySQL

    U->>F: Confirmar pedido
    F->>R: POST /pedidos/1<br/>x-access-token + {metodo_pago, platos}
    R->>S: verificar token
    S-->>R: válido, rol usuario, id 1
    R->>M: create_pedido(data, 1)
    M->>M: validate(data)
    M->>DB: ¿el usuario existe y está activo?
    M->>DB: precio y comercio de cada plato
    Note over M: calcula el total y controla<br/>que sean del mismo comercio
    M->>DB: INSERT Pedidos
    M->>DB: INSERT Detalle_Pedido (una fila por plato)
    M->>DB: COMMIT (todo junto)
    M-->>R: pedido en JSON
    R-->>F: 201 Created
    F-->>U: "¡Pedido confirmado!"

    alt Algún dato inválido
        M->>DB: ROLLBACK (no queda nada a medias)
        R-->>F: 400 / 404 con el mensaje
    end
```

---

## 6. Secuencia: cambio de estado y notificación

```mermaid
sequenceDiagram
    actor A as Administrador
    participant FA as Panel<br/>(admin/pedidos.js)
    participant R as API
    participant M as Pedido
    participant DB as MySQL
    participant FU as Sitio del usuario<br/>(notificaciones.js)
    actor U as Usuario

    A->>FA: "Marcar enviado"
    FA->>R: PUT /administradores/1/pedidos/5/estado<br/>{"estado": "enviado"}
    R->>M: cambiar_estado(1, 5, data)
    M->>DB: SELECT estado (¿es de este comercio?)
    Note over M: TRANSICIONES["en preparación"]<br/>contiene "enviado"
    M->>DB: UPDATE estado
    M->>DB: INSERT Notificaciones
    M->>DB: COMMIT
    R-->>FA: 200 OK

    loop cada 10 segundos (polling)
        FU->>R: GET /notificaciones/1?no_leidas=1
        R-->>FU: [ {mensaje: "Tu pedido #5 ahora está: enviado"} ]
    end
    FU-->>U: 🔔 1
```

---

## 7. Arquitectura del sistema

```mermaid
flowchart LR
    subgraph Cliente["Cliente web (navegador)"]
        UI["HTML + CSS<br/>user/ y admin/"]
        JS["JavaScript<br/>common.js: api(), sesión"]
        LS[("localStorage<br/>sesión y carrito")]
    end

    subgraph Servidor["Servidor (Flask)"]
        RT["routes/<br/>endpoints"]
        SEC["utils/security.py<br/>token_requerido"]
        MD["models/<br/>clases y lógica"]
        DBC["db/db_config.py"]
    end

    BD[("MySQL<br/>proyectoPedidosDeComidas")]

    UI --> JS
    JS <--> LS
    JS -- "HTTP + JSON<br/>x-access-token" --> RT
    RT --> SEC
    RT --> MD
    MD --> DBC
    DBC -- SQL --> BD
```
