from api.db.db_config import get_db_connection, DBError


class Comentario:
    """
    Modelo del recurso Comentario: la opinión y la calificación (1 a 5)
    que un usuario deja sobre un plato.
    """

    @classmethod
    def validate(cls, data):
        """
        Formato esperado:
        {
            "id_usuario": 1,
            "calificacion": 5,
            "comentario": "Muy rica"   (opcional)
        }
        Devuelve un mensaje de error, o None si los datos son válidos.
        """
        if not isinstance(data, dict):
            return "Se esperaba un objeto JSON"

        id_usuario = data.get("id_usuario")
        if not isinstance(id_usuario, int) or isinstance(id_usuario, bool):
            return "id_usuario debe ser un número entero"

        calificacion = data.get("calificacion")
        if not isinstance(calificacion, int) or isinstance(calificacion, bool) or not 1 <= calificacion <= 5:
            return "calificacion debe ser un número entero del 1 al 5"

        comentario = data.get("comentario")
        if comentario is not None and not isinstance(comentario, str):
            return "comentario debe ser un texto"
        if comentario is not None and len(comentario) > 500:
            return "comentario no puede superar los 500 caracteres"

        return None

    @classmethod
    def create_comentario(cls, id_plato, data):
        """Guarda el comentario y actualiza la calificación del plato, en una transacción."""
        error = cls.validate(data)
        if error:
            raise DBError(error)

        id_usuario = data["id_usuario"]
        calificacion = data["calificacion"]
        comentario = data.get("comentario")

        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            # 1) El plato tiene que existir y estar activo
            cursor.execute('SELECT 1 FROM Platos WHERE id_plato = %s AND activo = 1', (id_plato,))
            if not cursor.fetchone():
                raise DBError({"message": "Plato no encontrado", "code": 404})

            # 2) El usuario tiene que existir y estar activo
            cursor.execute('SELECT 1 FROM Usuarios WHERE id_usuario = %s AND activo = 1', (id_usuario,))
            if not cursor.fetchone():
                raise DBError({"message": "Usuario no encontrado", "code": 404})

            # 3) Solo se puede calificar un plato que el usuario ya recibió
            cursor.execute(
                '''SELECT 1
                   FROM Pedidos p
                   JOIN Detalle_Pedido dp ON dp.id_pedido = p.id_pedido
                   WHERE p.id_usuario = %s AND dp.id_plato = %s AND p.estado = 'entregado'
                   LIMIT 1''',
                (id_usuario, id_plato)
            )
            if not cursor.fetchone():
                raise DBError({
                    "message": "Solo podés calificar platos de pedidos que ya recibiste",
                    "code": 403
                })

            # 4) Un solo comentario por usuario y por plato
            cursor.execute(
                'SELECT 1 FROM Comentarios WHERE id_usuario = %s AND id_plato = %s AND activo = 1',
                (id_usuario, id_plato)
            )
            if cursor.fetchone():
                raise DBError({"message": "Ya calificaste este plato", "code": 409})

            # 5) Guardar el comentario
            cursor.execute(
                '''INSERT INTO Comentarios (id_usuario, id_plato, comentario, calificacion)
                   VALUES (%s, %s, %s, %s)''',
                (id_usuario, id_plato, comentario, calificacion)
            )
            id_comentario = cursor.lastrowid

            # 6) Sumar la calificación al plato (para calcular el promedio)
            cursor.execute(
                '''UPDATE Platos
                   SET suma_calificaciones = suma_calificaciones + %s,
                       cantidad_de_votantes = cantidad_de_votantes + 1
                   WHERE id_plato = %s''',
                (calificacion, id_plato)
            )

            connection.commit()
            return {
                "id_comentario": id_comentario,
                "id_plato": id_plato,
                "id_usuario": id_usuario,
                "calificacion": calificacion,
                "comentario": comentario
            }
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def get_comentarios_plato(cls, id_plato):
        """Comentarios de un plato, del más nuevo al más viejo, con el nombre de quien opinó."""
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute('SELECT 1 FROM Platos WHERE id_plato = %s AND activo = 1', (id_plato,))
            if not cursor.fetchone():
                raise DBError({"message": "Plato no encontrado", "code": 404})

            cursor.execute(
                '''SELECT c.id_comentario, u.nombre, c.calificacion, c.comentario, c.fecha_hora
                   FROM Comentarios c
                   JOIN Usuarios u ON u.id_usuario = c.id_usuario
                   WHERE c.id_plato = %s AND c.activo = 1
                   ORDER BY c.fecha_hora DESC, c.id_comentario DESC''',
                (id_plato,)
            )
            return [
                {
                    "id_comentario": fila[0],
                    "nombre_usuario": fila[1],
                    "calificacion": fila[2],
                    "comentario": fila[3],
                    "fecha_hora": fila[4].strftime("%Y-%m-%d %H:%M:%S")
                }
                for fila in cursor.fetchall()
            ]
        finally:
            cursor.close()
            connection.close()