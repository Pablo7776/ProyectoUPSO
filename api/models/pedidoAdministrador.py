from api.db.db_config import get_db_connection, DBError


class PedidoAdministrador():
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
    

    @classmethod
    def get_all_pedidosAdministrador(cls, id_administrador):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                '''
                SELECT DISTINCT p.id_pedido, p.id_usuario, p.fecha_hora, p.estado, p.precio_total, p.metodo_pago
                FROM Pedidos p
                JOIN Detalle_Pedido dp ON p.id_pedido = dp.id_pedido
                JOIN Platos pl ON dp.id_plato = pl.id_plato
                WHERE pl.id_administrador = %s
                ''',
                (id_administrador,)
            )
            pedidos = cursor.fetchall()
            print("Pedidos:", pedidos)  # Depuración

            if not pedidos:
                return []  # Retornar lista vacía si no hay pedidos

            lista_pedidos = []

            for pedido in pedidos:
                id_pedido = pedido[0]

                cursor.execute(
                    '''
                    SELECT pl.nombre, dp.cantidad 
                    FROM Detalle_Pedido dp
                    JOIN Platos pl ON dp.id_plato = pl.id_plato
                    WHERE dp.id_pedido = %s
                    ''',
                    (id_pedido,)
                )
                detalles = cursor.fetchall()
                print("Detalles:", detalles)  # Depuración

                detalles_lista = [
                    {"nombre": plato[0], "cantidad": plato[1]}
                    for plato in detalles
                ]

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

        except Exception as e:
            print(f"Error al recuperar los pedidos: {e}")  # Registrar error
            raise DBError(f"Error al recuperar los pedidos: {str(e)}")

        finally:
            cursor.close()
            conn.close()
