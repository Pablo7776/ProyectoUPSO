from api.db.db_config import get_db_connection, DBError
import datetime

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
        self._pagado = bool(fila[10])
        self._fecha_pago = fila[11]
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
            "pagado": self._pagado,
            "fecha_pago": self._fecha_pago.strftime("%Y-%m-%d %H:%M:%S") if self._fecha_pago else None,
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
                   u.nombre, u.direccion, a.nombre_del_comercio,
                   p.pagado, p.fecha_pago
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
            # 2) Verificar que el usuario exista y esté activo
            cursor.execute('SELECT 1 FROM Usuarios WHERE id_usuario = %s AND activo = 1', (id_usuario,))
            if not cursor.fetchone():
                raise DBError({"message": "Usuario no encontrado", "code": 404})

            # 3) Validar los platos contra la base y calcular el total
            lineas, precio_total, id_administrador = cls._calcular_platos(cursor, data["platos"])

            # 4) Insertar el pedido, ya con su comercio y su total
            cursor.execute(
                '''
                INSERT INTO Pedidos (id_usuario, id_administrador, metodo_pago, estado, precio_total)
                VALUES (%s, %s, %s, 'pendiente', %s)
                ''',
                (id_usuario, id_administrador, data["metodo_pago"], precio_total)
            )
            id_pedido = cursor.lastrowid  # id generado por AUTO_INCREMENT

            # 5) Insertar cada plato en Detalle_Pedido
            cls._guardar_detalle(cursor, id_pedido, lineas)

            # 6) Confirmar TODO junto. Si algo falló antes, nunca llega acá.
            connection.commit()

            # 7) Devolver el pedido con el mismo formato que el resto de las rutas
            return cls._buscar(cursor, "p.id_pedido = %s", (id_pedido,))[0]

        except Exception:
            connection.rollback()  # deshace todo lo que se haya insertado
            raise                  # relanza el error original, con su código

        finally:
            cursor.close()
            connection.close()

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
                'SELECT estado, metodo_pago, id_usuario FROM Pedidos WHERE id_pedido = %s AND id_administrador = %s',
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

            # Los pedidos en efectivo u otro medio se cobran al entregarlos
            metodo_pago = fila[1]
            if nuevo_estado == "entregado" and metodo_pago != "tarjeta":
                cursor.execute(
                    'UPDATE Pedidos SET pagado = 1, fecha_pago = NOW() WHERE id_pedido = %s',
                    (id_pedido,)
                )

            # Avisarle al usuario que su pedido cambió de estado
            id_usuario = fila[2]
            cursor.execute(
                '''INSERT INTO Notificaciones (id_usuario, id_pedido, mensaje)
                   VALUES (%s, %s, %s)''',
                (id_usuario, id_pedido, f"Tu pedido #{id_pedido} ahora está: {nuevo_estado}")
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

            # Un pedido ya pagado no se puede modificar (cambiaría el total cobrado)
            cursor.execute('SELECT pagado FROM Pedidos WHERE id_pedido = %s', (id_pedido,))
            if cursor.fetchone()[0]:
                raise DBError({"message": "El pedido ya está pagado y no se puede modificar", "code": 409})
            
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
    def get_historial(cls, id_usuario):
        """
        Historial del usuario: pedidos que ya terminaron
        (entregados o cancelados), del más nuevo al más viejo.
        """
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            return cls._buscar(
                cursor,
                "p.id_usuario = %s AND p.estado IN ('entregado', 'cancelado')",
                (id_usuario,)
            )
        finally:
            cursor.close()
            connection.close()


    @staticmethod
    def _validar_tarjeta(data):
        """
        Valida los datos de una tarjeta (pago simulado: no se guardan).
        Formato: {"numero_tarjeta": "4111111111111111", "vencimiento": "MM/AA", "cvv": "123"}
        Devuelve un mensaje de error, o None si son válidos.
        """
        if not isinstance(data, dict):
            return "Se esperaban los datos de la tarjeta"

        numero = str(data.get("numero_tarjeta", "")).replace(" ", "")
        if not numero.isdigit() or len(numero) != 16:
            return "numero_tarjeta debe tener 16 dígitos"

        cvv = str(data.get("cvv", ""))
        if not cvv.isdigit() or len(cvv) != 3:
            return "cvv debe tener 3 dígitos"

        vencimiento = str(data.get("vencimiento", ""))
        try:
            mes, anio = vencimiento.split("/")
            mes, anio = int(mes), 2000 + int(anio)
        except ValueError:
            return "vencimiento debe tener el formato MM/AA"
        if not 1 <= mes <= 12:
            return "vencimiento debe tener el formato MM/AA"

        hoy = datetime.date.today()
        if (anio, mes) < (hoy.year, hoy.month):
            return "La tarjeta está vencida"

        return None

    @classmethod
    def pagar_pedido(cls, id_usuario, id_pedido, data):
        """
        El usuario paga online un pedido con tarjeta (pago simulado).
        Los pedidos en efectivo u otro medio se pagan al recibirlos.
        """
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                'SELECT estado, metodo_pago, pagado FROM Pedidos WHERE id_pedido = %s AND id_usuario = %s',
                (id_pedido, id_usuario)
            )
            fila = cursor.fetchone()
            if not fila:
                raise DBError({"message": "Pedido no encontrado", "code": 404})

            estado, metodo_pago, pagado = fila
            if estado == "cancelado":
                raise DBError({"message": "No se puede pagar un pedido cancelado", "code": 409})
            if pagado:
                raise DBError({"message": "El pedido ya está pagado", "code": 409})
            if metodo_pago != "tarjeta":
                raise DBError({
                    "message": f"Los pedidos con pago en '{metodo_pago}' se pagan al recibirlos",
                    "code": 409
                })

            error = cls._validar_tarjeta(data)
            if error:
                raise DBError({"message": error, "code": 400})

            cursor.execute(
                'UPDATE Pedidos SET pagado = 1, fecha_pago = NOW() WHERE id_pedido = %s',
                (id_pedido,)
            )
            connection.commit()
            return cls._buscar(cursor, "p.id_pedido = %s", (id_pedido,))[0]
        finally:
            cursor.close()
            connection.close()