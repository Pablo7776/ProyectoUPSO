from api.db.db_config import get_db_connection, DBError


class Pedido():
    # Métodos de pago aceptados (los mismos del ENUM de la tabla Pedidos)
    METODOS_PAGO = ["tarjeta", "efectivo", "otro"]

    # Estados posibles de un pedido (los mismos del ENUM de la tabla Pedidos)
    ESTADOS = ["pendiente", "en preparación", "enviado", "entregado", "cancelado"]

    # Flujo de estados: desde cada estado, a cuáles se puede pasar.
    # Una lista vacía significa que es un estado final.
    TRANSICIONES = {
        "pendiente": ["en preparación", "cancelado"],
        "en preparación": ["enviado"],
        "enviado": ["entregado"],
        "entregado": [],
        "cancelado": [],
    }

    @classmethod
    def validate(cls, data):
        """
        Valida los datos que envía el cliente al crear o modificar un pedido.
        Formato esperado:
        {
            "metodo_pago": "tarjeta",
            "platos": [ {"id_plato": 1, "cantidad": 2}, ... ]
        }
        Devuelve un mensaje de error (str) o None si todo está bien.
        """
        if not isinstance(data, dict):
            return "Se esperaba un objeto JSON"

        if data.get("metodo_pago") not in cls.METODOS_PAGO:
            return f"metodo_pago debe ser uno de: {', '.join(cls.METODOS_PAGO)}"

        platos = data.get("platos")
        if not isinstance(platos, list) or len(platos) == 0:
            return "El pedido debe contener al menos un plato"

        ids_vistos = set()
        for plato in platos:
            if not isinstance(plato, dict):
                return "Cada plato debe ser un objeto con id_plato y cantidad"

            id_plato = plato.get("id_plato")
            cantidad = plato.get("cantidad")

            # En Python True/False también son int, por eso se excluye bool
            if not isinstance(id_plato, int) or isinstance(id_plato, bool):
                return "id_plato debe ser un número entero"
            if not isinstance(cantidad, int) or isinstance(cantidad, bool) or cantidad < 1:
                return "cantidad debe ser un número entero mayor a 0"

            if id_plato in ids_vistos:
                return f"El plato {id_plato} está repetido, usá la cantidad"
            ids_vistos.add(id_plato)

        return None

    # Constructor base
    def __init__(self, fila, platos=None):
        """
        Recibe una fila con las columnas en el orden de _buscar()
        y la lista de platos del pedido.
        """
        self._id = fila[0]
        self._id_usuario = fila[1]
        self._id_administrador = fila[2]
        self._fecha_hora = fila[3]
        self._estado = fila[4]
        self._precio_total = float(fila[5])
        self._metodo_pago = fila[6]
        self._nombre_usuario = fila[7]
        self._direccion_entrega = fila[8]
        self._nombre_comercio = fila[9]
        self._platos = platos or []

    # Conversión a objeto JSON
    def to_json(self):
        return {
            "id_pedido": self._id,
            "id_usuario": self._id_usuario,
            "nombre_usuario": self._nombre_usuario,
            "direccion_entrega": self._direccion_entrega,
            "id_administrador": self._id_administrador,
            "nombre_comercio": self._nombre_comercio,
            "fecha_hora": self._fecha_hora.strftime("%Y-%m-%d %H:%M:%S"),
            "estado": self._estado,
            "precio_total": self._precio_total,
            "metodo_pago": self._metodo_pago,
            "platos": self._platos
        }



    @staticmethod
    def _obtener_platos(cursor, id_pedido):
        """Devuelve la lista de platos (el detalle) de un pedido."""
        cursor.execute(
            '''
            SELECT dp.id_plato, pl.nombre, dp.cantidad, dp.subtotal
            FROM Detalle_Pedido dp
            JOIN Platos pl ON pl.id_plato = dp.id_plato
            WHERE dp.id_pedido = %s
            ''',
            (id_pedido,)
        )
        return [
            {"id_plato": f[0], "nombre": f[1], "cantidad": f[2], "subtotal": float(f[3])}
            for f in cursor.fetchall()
        ]

    @staticmethod
    def _buscar(cursor, filtro, parametros):
        """
        Busca pedidos que cumplan el filtro (un WHERE de SQL) y los devuelve
        como una lista de diccionarios JSON, cada uno con sus platos.
        """
        cursor.execute(
            f'''
            SELECT p.id_pedido, p.id_usuario, p.id_administrador, p.fecha_hora,
                   p.estado, p.precio_total, p.metodo_pago,
                   u.nombre, u.direccion, a.nombre_del_comercio
            FROM Pedidos p
            JOIN Usuarios u ON u.id_usuario = p.id_usuario
            JOIN Administradores a ON a.id_administrador = p.id_administrador
            WHERE {filtro}
            ORDER BY p.fecha_hora DESC, p.id_pedido DESC
            ''',
            parametros
        )
        filas = cursor.fetchall()
        return [Pedido(fila, Pedido._obtener_platos(cursor, fila[0])).to_json() for fila in filas]

    @staticmethod
    def _calcular_platos(cursor, platos):
        """
        Revisa cada plato pedido contra la base de datos:
        - que exista y esté activo,
        - que todos sean del mismo comercio.
        Devuelve (lineas, precio_total, id_administrador).
        Cada línea es (id_plato, cantidad, subtotal), lista para Detalle_Pedido.
        """
        lineas = []
        precio_total = 0.0
        id_administrador = None

        for plato in platos:
            cursor.execute(
                'SELECT precio, id_administrador FROM Platos WHERE id_plato = %s AND activo = 1',
                (plato["id_plato"],)
            )
            fila = cursor.fetchone()
            if not fila:
                raise DBError(f"El plato {plato['id_plato']} no existe o no está disponible")

            precio = float(fila[0])
            admin_del_plato = fila[1]

            # El primer plato define el comercio; los demás tienen que coincidir
            if id_administrador is None:
                id_administrador = admin_del_plato
            elif id_administrador != admin_del_plato:
                raise DBError("Todos los platos de un pedido deben ser del mismo comercio")

            subtotal = precio * plato["cantidad"]
            precio_total += subtotal
            lineas.append((plato["id_plato"], plato["cantidad"], subtotal))

        return lineas, precio_total, id_administrador

    @staticmethod
    def _guardar_detalle(cursor, id_pedido, lineas):
        """Inserta las líneas (id_plato, cantidad, subtotal) en Detalle_Pedido."""
        for id_plato, cantidad, subtotal in lineas:
            cursor.execute(
                '''
                INSERT INTO Detalle_Pedido (id_pedido, id_plato, cantidad, subtotal)
                VALUES (%s, %s, %s, %s)
                ''',
                (id_pedido, id_plato, cantidad, subtotal)
            )

    @staticmethod
    def _verificar_pendiente(cursor, id_usuario, id_pedido):
        """
        Comprueba que el pedido exista, sea del usuario y siga 'pendiente'.
        Si no, lanza un DBError con el código HTTP que corresponde.
        """
        cursor.execute(
            'SELECT estado FROM Pedidos WHERE id_pedido = %s AND id_usuario = %s',
            (id_pedido, id_usuario)
        )
        fila = cursor.fetchone()
        if not fila:
            raise DBError({"message": "Pedido no encontrado", "code": 404})
        if fila[0] != 'pendiente':
            raise DBError({
                "message": f"El pedido está '{fila[0]}' y ya no se puede modificar ni cancelar",
                "code": 409
            })

    @classmethod
    def create_pedido(cls, data, id_usuario):
        """
        Crea un nuevo pedido y su detalle en UNA sola transacción.
        """
        # 1) Validar el formato de los datos (pieza 1)
        error = cls.validate(data)
        if error:
            raise DBError(error)

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # 2) Validar los platos contra la base y calcular el total
            lineas, precio_total, id_administrador = cls._calcular_platos(cursor, data["platos"])

            # 3) Insertar el pedido, ya con su comercio y su total
            cursor.execute(
                '''
                INSERT INTO Pedidos (id_usuario, id_administrador, metodo_pago, estado, precio_total)
                VALUES (%s, %s, %s, 'pendiente', %s)
                ''',
                (id_usuario, id_administrador, data["metodo_pago"], precio_total)
            )
            id_pedido = cursor.lastrowid  # id generado por AUTO_INCREMENT

            # 4) Insertar cada plato en Detalle_Pedido
            cls._guardar_detalle(cursor, id_pedido, lineas)

            # 5) Confirmar TODO junto. Si algo falló antes, nunca llega acá.
            connection.commit()

        except Exception as e:
            connection.rollback()  # deshace todo lo que se haya insertado
            raise DBError(f"Error al crear el pedido: {e}")

        finally:
            cursor.close()
            connection.close()

        return {
            "id_pedido": id_pedido,
            "id_usuario": id_usuario,
            "id_administrador": id_administrador,
            "estado": "pendiente",
            "precio_total": precio_total,
            "metodo_pago": data["metodo_pago"],
            "platos": [
                {"id_plato": p, "cantidad": c, "subtotal": s} for p, c, s in lineas
            ]
        }

    @classmethod
    def get_all_pedidos(cls, id_usuario):
        """Todos los pedidos de un usuario, del más nuevo al más viejo."""
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            return cls._buscar(cursor, "p.id_usuario = %s", (id_usuario,))
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def get_pedido(cls, id_usuario, id_pedido):
        """Un pedido puntual del usuario. Devuelve None si no existe o no es suyo."""
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            pedidos = cls._buscar(cursor, "p.id_pedido = %s AND p.id_usuario = %s", (id_pedido, id_usuario))
            return pedidos[0] if pedidos else None
        finally:
            cursor.close()
            connection.close()


    @classmethod
    def get_pedidos_administrador(cls, id_administrador, estado=None):
        """
        Pedidos de TODOS los usuarios hechos al comercio de este administrador.
        Si se indica un estado, devuelve solo los pedidos en ese estado.
        """
        if estado is not None and estado not in cls.ESTADOS:
            raise DBError({"message": f"estado debe ser uno de: {', '.join(cls.ESTADOS)}", "code": 400})

        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            if estado:
                return cls._buscar(
                    cursor,
                    "p.id_administrador = %s AND p.estado = %s",
                    (id_administrador, estado)
                )
            return cls._buscar(cursor, "p.id_administrador = %s", (id_administrador,))
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def cambiar_estado(cls, id_administrador, id_pedido, data):
        """
        El administrador cambia el estado de un pedido de su comercio,
        respetando el flujo definido en TRANSICIONES.
        Body esperado: {"estado": "en preparación"}
        """
        nuevo_estado = data.get("estado") if isinstance(data, dict) else None
        if nuevo_estado not in cls.ESTADOS:
            raise DBError({"message": f"estado debe ser uno de: {', '.join(cls.ESTADOS)}", "code": 400})

        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                'SELECT estado FROM Pedidos WHERE id_pedido = %s AND id_administrador = %s',
                (id_pedido, id_administrador)
            )
            fila = cursor.fetchone()
            if not fila:
                raise DBError({"message": "Pedido no encontrado", "code": 404})

            estado_actual = fila[0]
            permitidos = cls.TRANSICIONES[estado_actual]
            if nuevo_estado not in permitidos:
                raise DBError({
                    "message": f"No se puede pasar de '{estado_actual}' a '{nuevo_estado}'. "
                               f"Permitidos: {', '.join(permitidos) or 'ninguno (estado final)'}",
                    "code": 409
                })

            cursor.execute(
                'UPDATE Pedidos SET estado = %s WHERE id_pedido = %s',
                (nuevo_estado, id_pedido)
            )
            connection.commit()
            return cls._buscar(cursor, "p.id_pedido = %s", (id_pedido,))[0]
        finally:
            cursor.close()
            connection.close()


    @classmethod
    def update_pedido(cls, id_usuario, id_pedido, data):
        """
        El usuario reemplaza los platos y/o el método de pago de su pedido.
        Solo se permite mientras el pedido esté 'pendiente'.
        """
        error = cls.validate(data)
        if error:
            raise DBError({"message": error, "code": 400})

        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cls._verificar_pendiente(cursor, id_usuario, id_pedido)
            lineas, precio_total, id_administrador = cls._calcular_platos(cursor, data["platos"])

            # Se borra el detalle anterior y se guarda el nuevo
            cursor.execute('DELETE FROM Detalle_Pedido WHERE id_pedido = %s', (id_pedido,))
            cls._guardar_detalle(cursor, id_pedido, lineas)

            cursor.execute(
                '''
                UPDATE Pedidos
                SET metodo_pago = %s, precio_total = %s, id_administrador = %s
                WHERE id_pedido = %s
                ''',
                (data["metodo_pago"], precio_total, id_administrador, id_pedido)
            )
            connection.commit()
            return cls._buscar(cursor, "p.id_pedido = %s", (id_pedido,))[0]

        except Exception:
            connection.rollback()
            raise  # se relanza el mismo error para que la ruta elija el código HTTP

        finally:
            cursor.close()
            connection.close()

    @classmethod
    def cancel_pedido(cls, id_usuario, id_pedido):
        """
        El usuario cancela su pedido. Solo se permite mientras esté 'pendiente'
        (el enunciado dice: antes de que entre en preparación).
        """
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cls._verificar_pendiente(cursor, id_usuario, id_pedido)
            cursor.execute(
                "UPDATE Pedidos SET estado = 'cancelado' WHERE id_pedido = %s",
                (id_pedido,)
            )
            connection.commit()
            return cls._buscar(cursor, "p.id_pedido = %s", (id_pedido,))[0]
        finally:
            cursor.close()
            connection.close()


    @classmethod
    def get_all_historialPedidos(cls, id_usuario):
        """
        Recupera el historial de pedidos de un usuario específico, incluyendo detalles de los platos y cantidades.
        """
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Obtener todos los pedidos del usuario
            cursor.execute(
                '''
                SELECT * FROM Pedidos
                WHERE id_usuario = %s
                ORDER BY fecha_hora DESC
                ''',
                (id_usuario,)
            )
            pedidos = cursor.fetchall()

            if not pedidos:
                raise DBError("No se encontraron pedidos para este usuario.")

            lista_pedidos = []

            for pedido in pedidos:
                id_pedido = pedido[0]

                # Obtener los detalles de cada pedido
                cursor.execute(
                    '''
                    SELECT p.nombre, dp.cantidad, dp.subtotal 
                    FROM Detalle_Pedido dp
                    JOIN Platos p ON dp.id_plato = p.id_plato
                    WHERE dp.id_pedido = %s
                    ''',
                    (id_pedido,)
                )
                detalles = cursor.fetchall()

                # Convertir detalles en una lista de diccionarios
                detalles_lista = [
                    {
                        "nombre_plato": plato[0],
                        "cantidad": plato[1],
                        "subtotal": float(plato[2])
                    }
                    for plato in detalles
                ]

                # Crear un diccionario del pedido con sus detalles
                pedido_objeto = {
                    "id_pedido": pedido[0],
                    "fecha_hora": pedido[2],
                    "estado": pedido[3],
                    "precio_total": float(pedido[4]),
                    "metodo_pago": pedido[5],
                    "platos": detalles_lista
                }
                lista_pedidos.append(pedido_objeto)

            return lista_pedidos

        except Exception as e:
            raise DBError(f"Error al recuperar el historial de pedidos: {str(e)}")

        finally:
            cursor.close()
            connection.close()
