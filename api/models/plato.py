from api.db.db_config import get_db_connection, DBError

class Plato():
    schema = {
        "nombre": str,
        "descripcion": str,
        "precio": float,
        "imagen": (str, type(None)),  # Puede ser una cadena o None
        "id_categoria": int,
        "calificacion_promedio": (float, type(None))  # Opcional, puede ser None
    }

    @classmethod
    def validate(cls, data):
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
        self._id = data[0]
        self._nombre = data[1]
        self._descripcion = data[2]
        self._precio = float(data[3])  # Convertimos a float explícitamente
        self._imagen = data[4]
        self._id_categoria = data[5]
        self._suma_calificaciones = float(data[6]) if data[6] is not None else 0
        self._cantidad_de_votantes = int(data[7]) if data[7] is not None else 0
        self._id_admin = data[8]

    # Conversión a objeto JSON
    def to_json(self):
        promedio = (
            self._suma_calificaciones / self._cantidad_de_votantes
            if self._cantidad_de_votantes > 0
            else None
        )
        return {
            "id": self._id,
            "nombre": self._nombre,
            "descripcion": self._descripcion,
            "precio": self._precio,
            "imagen": self._imagen,
            "id_categoria": self._id_categoria,
            "calificacion_promedio": promedio,
            "id_administrador": self._id_admin
        }

    @classmethod
    def create_plato(cls, data, id_administrador):
        # Validar la entrada antes de interactuar con la base de datos
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")
        
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Controlar si el plato ya está registrado (por nombre)
            nombre = data["nombre"]
            cursor.execute('SELECT * FROM Platos WHERE nombre = %s AND id_administrador = %s', (nombre, id_administrador))
            row = cursor.fetchone()

            if row is not None:
                raise DBError("Plato ya registrado")

            # Insertar en la base de datos
            descripcion = data["descripcion"]
            precio = data["precio"]
            imagen = data.get("imagen", None)  # Imagen puede ser opcional
            id_categoria = data["id_categoria"]

            cursor.execute(
                '''
                INSERT INTO Platos (nombre, descripcion, precio, imagen, id_categoria, suma_calificaciones, cantidad_de_votantes, id_administrador) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ''',
                (nombre, descripcion, precio, imagen, id_categoria, 0, 0, id_administrador)
            )
            connection.commit()

            # Obtener el id del último recurso insertado
            cursor.execute('SELECT LAST_INSERT_ID()')
            row = cursor.fetchone()
            id = row[0]

            # Recuperar ese recurso desde la tabla para retornar
            cursor.execute('SELECT * FROM Platos WHERE id_plato = %s', (id,))
            nuevo = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al crear el plato: {str(e)}")

        finally:
            cursor.close()
            connection.close()

        return Plato(nuevo).to_json()


    @classmethod   
    def get_all_platos(cls, id_usuario):
        #return {"columna1":"valor1"}
        conn=get_db_connection()
        cursor=conn.cursor()
        cursor.execute('SELECT * FROM Platos WHERE id_usuario = %s', (id_usuario,))
        data=cursor.fetchall()
        cursor.close()
        conn.close()
        print(data)

        if len(data) > 0:
            lista = []
            for fila in data:
                objeto = Plato(fila).to_json()
                lista.append(objeto)
            return lista
        
        raise DBError("No existe el recurso solicitado")
    


    
    
    @classmethod
    def get_plato_by_id(cls, id):
        #return {"columna1":"valor1"}
        conn=get_db_connection()
        cursor=conn.cursor()
        cursor.execute('SELECT * FROM Platos WHERE id_plato = {0}'.format(id))
        data=cursor.fetchall()
        cursor.close()
        conn.close()
        print(data)

        if len(data) > 0:
            return Plato(data[0]).to_json()
        
        raise DBError("No existe el recurso solicitado")
    


    @classmethod
    def update_plato(cls, id, data, id_usuario):
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")
        
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Verificar si el recurso existe y pertenece al usuario
            cursor.execute('SELECT * FROM Platos WHERE id_plato = %s AND id_usuario = %s', (id, id_usuario))
            row = cursor.fetchone()

            if row is None:
                raise DBError("No existe el recurso solicitado o no tienes permisos para modificarlo")
            
            # Verificar si el nombre del plato ya está registrado por otro plato del mismo usuario
            nombre = data["nombre"]
            cursor.execute(
                '''
                SELECT * FROM Platos 
                WHERE nombre = %s AND id_plato != %s AND id_usuario = %s
                ''', 
                (nombre, id, id_usuario)
            )
            row = cursor.fetchone()

            if row is not None:
                raise DBError("Plato ya registrado con ese nombre por el mismo usuario")
            
            # Actualizar los datos en la base de datos
            descripcion = data["descripcion"]
            precio = data["precio"]
            imagen = data["imagen"]
            id_categoria = data["id_categoria"]
            cursor.execute(
                '''
                UPDATE Platos 
                SET nombre = %s, descripcion = %s, precio = %s, imagen = %s, id_categoria = %s 
                WHERE id_plato = %s AND id_usuario = %s
                ''',
                (nombre, descripcion, precio, imagen, id_categoria, id, id_usuario)
            )
            connection.commit()

            # Recuperar el recurso actualizado
            cursor.execute('SELECT * FROM Platos WHERE id_plato = %s AND id_usuario = %s', (id, id_usuario))
            actualizado = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al actualizar el plato: {str(e)}")
        finally:
            cursor.close()
            connection.close()

        return Plato(actualizado).to_json()


    @classmethod
    def delete_plato(cls, id, id_usuario):
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Verificar si el plato pertenece al usuario
            cursor.execute('SELECT * FROM Platos WHERE id_plato = %s AND id_usuario = %s', (id, id_usuario))
            row = cursor.fetchone()

            if row is None:
                raise DBError("El plato no existe o no pertenece al usuario")

            # Borrar el plato
            cursor.execute('DELETE FROM Platos WHERE id_plato = %s', (id,))
            connection.commit()
            rowcount = cursor.rowcount

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al borrar el plato: {str(e)}")

        finally:
            cursor.close()
            connection.close()

        if rowcount > 0:
            return {"id elemento eliminado": id}

        raise DBError("No se pudo borrar el plato")
