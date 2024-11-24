from api.db.db_config import get_db_connection, DBError

class Categoria():
    schema = {
        "nombre": str
    }

    @classmethod
    def validate(cls, data):
        if data is None or type(data) != dict:
            return False

        # Control: ¿data contiene todas las claves?
        for key in cls.schema:
            if key not in data:
                return False

            # Control: ¿cada valor es del tipo correcto?
            if type(data[key]) != cls.schema[key]:
                return False

        # Aquí no es necesario validar una categoría porque solo tenemos "nombre"
        return True

    # Constructor base (se tiene en cuenta el orden de las columnas en la base de datos!)
    def __init__(self, data):
        self._id = data[0]
        self._nombre = data[1]

    # Conversión a objeto JSON
    def to_json(self):
        return {
            "id": self._id,
            "nombre": self._nombre
        }

    @classmethod
    def create_categoria(cls, data):
        # Validar la entrada antes de interactuar con la base de datos
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Control si la categoría ya está registrada
            nombre = data["nombre"]
            cursor.execute('SELECT * FROM Categorias WHERE nombre = %s', (nombre,))
            row = cursor.fetchone()

            if row is not None:
                raise DBError("Categoría ya registrada")

            # Insertar en la base de datos
            cursor.execute(
                'INSERT INTO Categorias (nombre) VALUES (%s)',
                (nombre,)  # Debería ser una tupla con un solo valor
            )
            connection.commit()

            # Obtener el id del último recurso insertado
            cursor.execute('SELECT LAST_INSERT_ID()')
            row = cursor.fetchone()
            id_categoria = row[0]  # Asegúrate de usar el nombre correcto para el ID

            # Recuperar ese recurso desde la tabla para retornar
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
    def get_all_categoria(cls):
        #return {"columna1":"valor1"}
        conn=get_db_connection()
        cursor=conn.cursor()
        cursor.execute('SELECT * FROM Categorias')
        data=cursor.fetchall()
        cursor.close()
        conn.close()
        print(data)

        if len(data) > 0:
            lista = []
            for fila in data:
                objeto = Categoria(fila).to_json()
                lista.append(objeto)
            return lista
        
        raise DBError("No existe el recurso solicitado")
    


    @classmethod   
    def get_categoria_by_id(cls, id):
        #return {"columna1":"valor1"}
        conn=get_db_connection()
        cursor=conn.cursor()
        cursor.execute('SELECT * FROM Categorias WHERE id_categoria = {0}'.format(id))
        data=cursor.fetchall()
        cursor.close()
        conn.close()
        print(data)

        if len(data) > 0:
            return Categoria(data[0]).to_json()
        
        raise DBError("No existe el recurso solicitado")
    


    @classmethod
    def update_categoria(cls, id, data):
        # Validar la entrada
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")

        # Conectar a la base de datos
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Extraer el nombre desde los datos recibidos
            nombre = data["nombre"]

            # Verificar si la categoría existe y no pertenece al mismo ID
            cursor.execute(
                'SELECT * FROM Categorias WHERE id_categoria = %s', (id,)
            )
            row = cursor.fetchone()

            if row is None:
                raise DBError("No existe el recurso solicitado")

            # Verificar si el nombre ya está registrado por otra categoría
            cursor.execute(
                'SELECT * FROM Categorias WHERE nombre = %s AND id_categoria != %s', (nombre, id)
            )
            row = cursor.fetchone()

            if row is not None:
                raise DBError("Categoría ya registrada con ese nombre")

            # Actualizar los datos en la tabla
            cursor.execute(
                'UPDATE Categorias SET nombre = %s WHERE id_categoria = %s',
                (nombre, id)
            )
            connection.commit()

            # Recuperar la categoría actualizada
            cursor.execute(
                'SELECT * FROM Categorias WHERE id_categoria = %s', (id,)
            )
            actualizado = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al actualizar la categoría: {str(e)}")

        finally:
            # Cerrar la conexión
            cursor.close()
            connection.close()

        # Retornar la categoría actualizada como JSON
        return Categoria(actualizado).to_json()



    

    @classmethod
    def delete_categoria(cls, id):
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute('DELETE FROM Categorias WHERE id_categoria = %s', (id,))
        connection.commit()
        rowcount = cursor.rowcount
        cursor.close()
        connection.close()
        if rowcount > 0:
            return {"id elemento eliminado": id}
        
        raise DBError("No existe el recurso solicitado")