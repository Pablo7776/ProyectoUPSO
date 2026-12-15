from api.db.db_config import get_db_connection, DBError


class Notificacion:
    """
    Modelo del recurso Notificación: avisos que recibe un usuario
    cuando cambia el estado de uno de sus pedidos.
    """

    @classmethod
    def get_notificaciones(cls, id_usuario, solo_no_leidas=False):
        """Notificaciones del usuario, de la más nueva a la más vieja."""
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            filtro = "AND leida = 0" if solo_no_leidas else ""
            cursor.execute(
                f'''SELECT id_notificacion, id_pedido, mensaje, leida, fecha_hora
                    FROM Notificaciones
                    WHERE id_usuario = %s {filtro}
                    ORDER BY fecha_hora DESC, id_notificacion DESC''',
                (id_usuario,)
            )
            return [
                {
                    "id_notificacion": fila[0],
                    "id_pedido": fila[1],
                    "mensaje": fila[2],
                    "leida": bool(fila[3]),
                    "fecha_hora": fila[4].strftime("%Y-%m-%d %H:%M:%S")
                }
                for fila in cursor.fetchall()
            ]
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def marcar_leidas(cls, id_usuario):
        """Marca como leídas todas las notificaciones nuevas del usuario."""
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                'UPDATE Notificaciones SET leida = 1 WHERE id_usuario = %s AND leida = 0',
                (id_usuario,)
            )
            cantidad = cursor.rowcount  # cuántas filas se modificaron
            connection.commit()
            return {"message": f"{cantidad} notificaciones marcadas como leídas"}
        finally:
            cursor.close()
            connection.close()