from api.db.db_config import get_db_connection, DBError


class Pedido():
    # Definimos el esquema para validar datos de entrada
    schema = {
        "id_usuario": int,
        "fecha_hora": (str, type(None)),  # Puede ser una cadena o None (opcional, por defecto la fecha actual)
        "estado": str,
        "precio_total": float,
        "metodo_pago": str
    }

    @classmethod
    def validate(cls, data):
        """
        Valida que los datos proporcionados coincidan con el esquema definido.
        """
        if data is None or type(data) != dict:
            return False

        # Verificar que los datos contienen todas las claves necesarias
        for key, value_type in cls.schema.items():
            if key not in data:
                return False

            # Verificar que el valor sea del tipo esperado
            if not isinstance(data[key], value_type):
                return False

        return True

    # Constructor base
    def __init__(self, data):
        """
        Inicializa una instancia de Pedido con los datos proporcionados.
        """
        self._id = data[0]
        self._id_usuario = data[1]
        self._fecha_hora = data[2]
        self._estado = data[3]
        self._precio_total = float(data[4])  # Convertimos a float explícitamente
        self._metodo_pago = data[5]

    # Conversión a objeto JSON
    def to_json(self):
        """
        Convierte la instancia del pedido a un diccionario JSON.
        """
        return {
            "id": self._id,
            "id_usuario": self._id_usuario,
            "fecha_hora": self._fecha_hora,
            "estado": self._estado,
            "precio_total": self._precio_total,
            "metodo_pago": self._metodo_pago
        }

    @classmethod
    def create_pedido(cls, data):
        """
        Crea un nuevo pedido y sus detalles en la base de datos.
        """
        # Validar entrada
        if not data or "id_usuario" not in data or "metodo_pago" not in data or "platos" not in data:
            raise DBError("Datos del pedido incompletos")

        if not isinstance(data["platos"], list) or len(data["platos"]) == 0:
            raise DBError("El pedido debe contener al menos un plato")

        if data["metodo_pago"] not in ["tarjeta", "efectivo", "otro"]:
            raise DBError("Método de pago no válido")

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Insertar el pedido principal
            id_usuario = data["id_usuario"]
            metodo_pago = data["metodo_pago"]

            cursor.execute(
                '''
                INSERT INTO Pedidos (id_usuario, metodo_pago, estado, precio_total)
                VALUES (%s, %s, %s, %s)
                ''',
                (id_usuario, metodo_pago, "pendiente", 0.0)
            )
            connection.commit()

            # Obtener el ID del pedido recién creado
            cursor.execute('SELECT LAST_INSERT_ID()')
            row = cursor.fetchone()
            id_pedido = row[0]

            # Procesar los detalles del pedido
            precio_total = 0.0
            for plato in data["platos"]:
                if "id_plato" not in plato or "cantidad" not in plato:
                    raise DBError("Cada plato debe tener id_plato y cantidad")

                # Verificar que el plato existe y obtener su precio
                cursor.execute('SELECT precio FROM Platos WHERE id_plato = %s', (plato["id_plato"],))
                row = cursor.fetchone()
                if not row:
                    raise DBError(f"Plato con id_plato {plato['id_plato']} no encontrado")

                precio = row[0]
                subtotal = precio * plato["cantidad"]
                precio_total += subtotal

                # Insertar en la tabla Detalle_Pedido
                cursor.execute(
                    '''
                    INSERT INTO Detalle_Pedido (id_pedido, id_plato, cantidad, subtotal)
                    VALUES (%s, %s, %s, %s)
                    ''',
                    (id_pedido, plato["id_plato"], plato["cantidad"], subtotal)
                )

            # Actualizar el precio total en el pedido
            cursor.execute(
                '''
                UPDATE Pedidos SET precio_total = %s WHERE id_pedido = %s
                ''',
                (precio_total, id_pedido)
            )
            connection.commit()

            # Recuperar el pedido recién creado
            cursor.execute('SELECT * FROM Pedidos WHERE id_pedido = %s', (id_pedido,))
            nuevo_pedido = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al crear el pedido: {str(e)}")

        finally:
            cursor.close()
            connection.close()

        return {
            "id_pedido": nuevo_pedido[0],
            "id_usuario": nuevo_pedido[1],
            "fecha_hora": nuevo_pedido[2],
            "estado": nuevo_pedido[3],
            "precio_total": nuevo_pedido[4],
            "metodo_pago": nuevo_pedido[5],
            "platos": data["platos"]  # Devolvemos los platos enviados
        }
