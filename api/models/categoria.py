from api.db.db_config import get_db_connection, DBError

class Categoria:
    schema = {
        "nombre": str,
        "activo": bool  # Nuevo campo agregado al esquema
    }


    @classmethod
    def validate(cls, data):
        if data is None or type(data) != dict:
            return False

        # Validar si data contiene todas las claves y tipos correctos
        for key in cls.schema:
            if key not in data or type(data[key]) != cls.schema[key]:
                return False

        return True

    # Constructor base
    def __init__(self, data):
        self._id = data[0]
        self._nombre = data[1]
        self._id_admin = data[2]
        self._activo = bool(data[3])  # Convertir a booleano explícitamente

    # Conversión a objeto JSON
    def to_json(self):
        return {
            "id": self._id,
            "nombre": self._nombre,
            "id_administrador": self._id_admin,
            "activo": self._activo
        }


    @classmethod
    def create_categoria(cls, data, id_administrador):
        # Validar los datos del cuerpo (sin incluir id_administrador)
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Verificar si la categoría ya está registrada para este usuario
            nombre = data["nombre"]
            activo = data.get("activo", True)  # Por defecto, activo es True

            cursor.execute(
                'SELECT * FROM Categorias WHERE nombre = %s AND id_administrador = %s AND activo = %s',
                (nombre, id_administrador, 1)
            )
            row = cursor.fetchone()

            if row is not None:
                raise DBError("La categoría ya está registrada para este usuario")

            # Insertar la categoría con el id_usuario y el campo activo
            cursor.execute(
                'INSERT INTO Categorias (nombre, id_administrador, activo) VALUES (%s, %s, %s)',
                (nombre, id_administrador, activo)
            )
            connection.commit()

            # Obtener el ID del último recurso insertado
            cursor.execute('SELECT LAST_INSERT_ID()')
            row = cursor.fetchone()
            id_categoria = row[0]

            # Recuperar el recurso insertado
            cursor.execute('SELECT * FROM Categorias WHERE id_categoria = %s', (id_categoria,))
            nuevo = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al crear la categoría: {str(e)}")

        finally:
            cursor.close()
            connection.close()

        return Categoria(nuevo).to_json()


    @classmethod   
    def get_all_categoria(cls, id_administrador):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Solo seleccionar categorías activas
            cursor.execute(
                'SELECT * FROM Categorias WHERE id_administrador = %s AND activo = 1',
                (id_administrador,)
            )
            data = cursor.fetchall()
        except Exception as e:
            raise DBError(f"Error al obtener categorías: {str(e)}")
        finally:
            cursor.close()
            conn.close()

        if data:
            lista = [Categoria(fila).to_json() for fila in data]
            return lista

        raise DBError("No existen categorías activas para este administrador")
    

    @classmethod   
    def get_all_categoria(cls, id_administrador):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Solo seleccionar categorías activas
            cursor.execute(
                'SELECT * FROM Categorias WHERE id_administrador = %s AND activo = 1',
                (id_administrador,)
            )
            data = cursor.fetchall()
        except Exception as e:
            raise DBError(f"Error al obtener categorías: {str(e)}")
        finally:
            cursor.close()
            conn.close()

        if data:
            lista = [Categoria(fila).to_json() for fila in data]
            return lista

        raise DBError("No existen categorías activas para este administrador")


    @classmethod
    def get_categoria_by_id(cls, id, id_administrador):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Solo seleccionar categorías activas
            cursor.execute(
                'SELECT * FROM Categorias WHERE id_categoria = %s AND id_administrador = %s AND activo = 1',
                (id, id_administrador)
            )
            data = cursor.fetchone()
        except Exception as e:
            raise DBError(f"Error al obtener la categoría: {str(e)}")
        finally:
            cursor.close()
            conn.close()

        if data:
            return Categoria(data).to_json()

        raise DBError("No existe la categoría solicitada o está inactiva")
    

    @classmethod
    def update_categoria(cls, id, id_administrador, data):
        # Validar la entrada
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Extraer los datos desde la entrada
            nombre = data["nombre"]
            activo = data.get("activo", True)  # Por defecto, activo es True

            # Verificar si la categoría existe
            cursor.execute(
                'SELECT * FROM Categorias WHERE id_categoria = %s AND id_administrador = %s',
                (id, id_administrador)
            )
            row = cursor.fetchone()

            if row is None:
                raise DBError("No existe el recurso solicitado")

            # Verificar si el nombre ya está registrado por otra categoría
            cursor.execute(
                'SELECT * FROM Categorias WHERE nombre = %s AND id_categoria != %s AND id_administrador = %s',
                (nombre, id, id_administrador)
            )
            row = cursor.fetchone()

            if row is not None:
                raise DBError("Categoría ya registrada con ese nombre")

            # Actualizar los datos en la tabla
            cursor.execute(
                'UPDATE Categorias SET nombre = %s, activo = %s WHERE id_categoria = %s AND id_administrador = %s',
                (nombre, activo, id, id_administrador)
            )
            connection.commit()

            # Recuperar la categoría actualizada
            cursor.execute(
                'SELECT * FROM Categorias WHERE id_categoria = %s AND id_administrador = %s',
                (id, id_administrador)
            )
            actualizado = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al actualizar la categoría: {str(e)}")

        finally:
            cursor.close()
            connection.close()

        return Categoria(actualizado).to_json()


    @classmethod
    def delete_categoria(cls, id, id_administrador):
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Realizar el borrado lógico estableciendo activo a 0
            cursor.execute(
                'UPDATE Categorias SET activo = 0 WHERE id_categoria = %s AND id_administrador = %s',
                (id, id_administrador)
            )
            connection.commit()

            # Verificar si alguna fila fue afectada
            rowcount = cursor.rowcount
        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al eliminar la categoría: {str(e)}")
        finally:
            cursor.close()
            connection.close()

        if rowcount > 0:
            return {"id elemento eliminado": id}

        raise DBError("No existe el recurso solicitado o ya está inactivo")