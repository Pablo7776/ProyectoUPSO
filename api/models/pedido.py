from api.db.db_config import get_db_connection, DBError


class Pedido():
    # Métodos de pago aceptados (los mismos del ENUM de la tabla Pedidos)
    METODOS_PAGO = ["tarjeta", "efectivo", "otro"]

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
        self._id_user = data[6]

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
            "metodo_pago": self._metodo_pago,
            "id_usuario": self._id_user
        }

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
            for id_plato, cantidad, subtotal in lineas:
                cursor.execute(
                    '''
                    INSERT INTO Detalle_Pedido (id_pedido, id_plato, cantidad, subtotal)
                    VALUES (%s, %s, %s, %s)
                    ''',
                    (id_pedido, id_plato, cantidad, subtotal)
                )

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

    # @classmethod
    # def get_all_pedidos(cls):
    #     """
    #     Recupera todos los pedidos y sus detalles de la base de datos.
    #     """
    #     conn = get_db_connection()
    #     cursor = conn.cursor()
    #     try:
    #         # Obtener todos los pedidos
    #         cursor.execute('SELECT * FROM Pedidos')
    #         pedidos = cursor.fetchall()
    #         print(pedidos)  # Depuración: mostrar pedidos crudos

    #         if len(pedidos) > 0:
    #             lista_pedidos = []

    #             for pedido in pedidos:
    #                 id_pedido = pedido[0]

    #                 # Obtener los detalles del pedido
    #                 cursor.execute(
    #                     '''
    #                     SELECT p.nombre, dp.cantidad 
    #                     FROM Detalle_Pedido dp
    #                     JOIN Platos p ON dp.id_plato = p.id_plato
    #                     WHERE dp.id_pedido = %s
    #                     ''',
    #                     (id_pedido,)
    #                 )
    #                 detalles = cursor.fetchall()

    #                 # Convertir detalles en una lista de diccionarios
    #                 detalles_lista = [
    #                     {"nombre": plato[0], "cantidad": plato[1]}
    #                     for plato in detalles
    #                 ]

    #                 # Crear un diccionario del pedido con sus detalles
    #                 pedido_objeto = {
    #                     "id": pedido[0],
    #                     "id_usuario": pedido[1],
    #                     "fecha_hora": pedido[2],
    #                     "estado": pedido[3],
    #                     "precio_total": float(pedido[4]),
    #                     "metodo_pago": pedido[5],
    #                     "platos": detalles_lista
    #                 }
    #                 lista_pedidos.append(pedido_objeto)

    #             return lista_pedidos

    #         # Si no hay pedidos, lanzar un error
    #         raise DBError("No existen pedidos en la base de datos")
    #     except Exception as e:
    #         raise DBError(f"Error al recuperar los pedidos: {str(e)}")
    #     finally:
    #         cursor.close()
    #         conn.close()

    @classmethod
    def get_all_pedidos(cls, id_usuario):
        """
        Recupera todos los pedidos de un usuario específico y sus detalles de la base de datos.
        """
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Obtener los pedidos del usuario específico
            cursor.execute(
                '''
                SELECT * FROM Pedidos WHERE id_usuario = %s
                ''', 
                (id_usuario,)
            )
            pedidos = cursor.fetchall()
            print(pedidos)  # Depuración: mostrar pedidos crudos

            if len(pedidos) > 0:
                lista_pedidos = []

                for pedido in pedidos:
                    id_pedido = pedido[0]

                    # Obtener los detalles del pedido
                    cursor.execute(
                        '''
                        SELECT p.nombre, dp.cantidad 
                        FROM Detalle_Pedido dp
                        JOIN Platos p ON dp.id_plato = p.id_plato
                        WHERE dp.id_pedido = %s
                        ''',
                        (id_pedido,)
                    )
                    detalles = cursor.fetchall()

                    # Convertir detalles en una lista de diccionarios
                    detalles_lista = [
                        {"nombre": plato[0], "cantidad": plato[1]}
                        for plato in detalles
                    ]

                    # Crear un diccionario del pedido con sus detalles
                    pedido_objeto = {
                        "id": pedido[0],
                        "id_usuario": pedido[1],
                        "fecha_hora": pedido[2],
                        "estado": pedido[3],
                        "precio_total": float(pedido[4]),
                        "metodo_pago": pedido[5],
                        "platos": detalles_lista
                    }
                    lista_pedidos.append(pedido_objeto)

                return lista_pedidos

            # Si no hay pedidos, lanzar un error
            raise DBError("No existen pedidos para este usuario en la base de datos")

        except Exception as e:
            raise DBError(f"Error al recuperar los pedidos: {str(e)}")

        finally:
            cursor.close()
            conn.close()




    @classmethod
    def update_pedidos(cls, id):
    
            connection = get_db_connection()
            cursor = connection.cursor()

            # Verificar si el pedido existe
            cursor.execute('SELECT * FROM Pedidos WHERE id_pedido = %s', (id,))
            row = cursor.fetchone()
            print("|||||||||||||||||||||||||||")
            print(id)
            print("|||||||||||||||||||||||||||")
            if not row:
                raise DBError("Pedido no encontrado")

            # Obtener el estado actual
            estado_actual = row[3]  
            print(estado_actual)
            # Lógica para actualizar el estado basado en el estado actual
            if estado_actual == 'pendiente':
                nuevo_estado = 'en preparación'
            elif estado_actual == 'en preparación':
                nuevo_estado = 'enviado'
            elif estado_actual == 'enviado':
                nuevo_estado = 'entregado'
            else:
                raise DBError(f"El estado '{estado_actual}' no puede ser actualizado.")

            # Actualizar el estado del pedido
            cursor.execute(
                'UPDATE Pedidos SET estado = %s WHERE id_pedido = %s',
                (nuevo_estado, id)
            )
            connection.commit()


    @classmethod
    def cancel_pedidos(cls, id_pedido, id_usuario):
        """
        Cancela un pedido solo si está en estado 'en preparación'.
        """
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Verificar si el pedido pertenece al usuario y su estado
            cursor.execute(
                '''
                SELECT estado FROM Pedidos 
                WHERE id_pedido = %s AND id_usuario = %s
                ''',
                (id_pedido, id_usuario)
            )
            row = cursor.fetchone()

            if not row:
                raise DBError("Pedido no encontrado o no pertenece al usuario.")

            estado_actual = row[0]

            # Verificar si el estado es 'en preparación'
            if estado_actual != 'en preparación':
                raise DBError("El pedido no puede ser cancelado porque no está en preparación.")

            # Actualizar el estado del pedido a 'cancelado'
            cursor.execute(
                '''
                UPDATE Pedidos
                SET estado = %s
                WHERE id_pedido = %s
                ''',
                ('cancelado', id_pedido)
            )
            connection.commit()

            return {"id_pedido": id_pedido, "estado": "cancelado"}

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al cancelar el pedido: {str(e)}")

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
