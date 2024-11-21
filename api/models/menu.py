from api.db.db_config import get_db_connection, DBError

class Menu():
    schema = {
        "plato": str,
        "descripcion": str,
        "precio": int,
        "categoria": str  # Cambiamos ENUM a str, validaremos manualmente los valores aceptados
    }

    VALID_CATEGORIES = {"entrada", "plato principal", "postre"}

    @classmethod
    def validate(cls, data):
        if data is None or type(data) != dict:
            return False

        # Control: ¿data contiene todas las claves?
        for key in cls.schema:  # Se utiliza cls.schema en lugar de Menu.schema
            if key not in data:
                return False

            # Control: ¿cada valor es del tipo correcto?
            if type(data[key]) != cls.schema[key]:
                return False

        # Validar que la categoría sea válida
        if data["categoria"] not in cls.VALID_CATEGORIES:
            return False

        return True

    # Constructor base (se tiene en cuenta el orden de las columnas en la base de datos!)
    def __init__(self, data):
        self._id = data[0]
        self._plato = data[1]
        self._descripcion = data[2]
        self._precio = data[3]
        self._categoria = data[4]

    # Conversión a objeto JSON
    def to_json(self):
        return {
            "id": self._id,
            "plato": self._plato,
            "descripcion": self._descripcion,
            "precio": self._precio,
            "categoria": self._categoria
        }

    
    @classmethod   
    def get_menu_by_id(cls, id):
        #return {"columna1":"valor1"}
        conn=get_db_connection()
        cursor=conn.cursor()
        cursor.execute('SELECT * FROM gestionMenu WHERE id = {0}'.format(id))
        data=cursor.fetchall()
        cursor.close()
        conn.close()
        print(data)

        if len(data) > 0:
            return Menu(data[0]).to_json()
        
        raise DBError("No existe el recurso solicitado")
    
    @classmethod   
    def get_all_menus(cls):
        #return {"columna1":"valor1"}
        conn=get_db_connection()
        cursor=conn.cursor()
        cursor.execute('SELECT * FROM gestionMenu')
        data=cursor.fetchall()
        cursor.close()
        conn.close()
        print(data)

        if len(data) > 0:
            lista = []
            for fila in data:
                objeto = Menu(fila).to_json()
                lista.append(objeto)
            return lista
        
        raise DBError("No existe el recurso solicitado")
    

    @classmethod
    def create_menu(cls, data):
        # Validar la entrada antes de interactuar con la base de datos
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")
        
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Control si el plato ya está registrado
            plato = data["plato"]
            cursor.execute('SELECT * FROM gestionMenu WHERE plato = %s', (plato,))
            row = cursor.fetchone()

            if row is not None:
                raise DBError("Plato ya registrado")

            # Insertar en la base de datos
            precio = data["precio"]
            descripcion = data["descripcion"]
            categoria = data["categoria"]
            cursor.execute(
                'INSERT INTO gestionMenu (plato, descripcion, precio, categoria) VALUES (%s, %s, %s, %s)',
                (plato, descripcion, precio, categoria)
            )
            connection.commit()

            # Obtener el id del último recurso insertado
            cursor.execute('SELECT LAST_INSERT_ID()')
            row = cursor.fetchone()
            id = row[0]

            # Recuperar ese recurso desde la tabla para retornar
            cursor.execute('SELECT * FROM gestionMenu WHERE id = %s', (id,))
            nuevo = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al crear el menú: {str(e)}")

        finally:
            cursor.close()
            connection.close()

        return Menu(nuevo).to_json()



    
    @classmethod
    def update_menu(cls, id, data):
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")
        
        connection = get_db_connection()
        cursor = connection.cursor()

        # Control si existe el recurso
        cursor.execute('SELECT * FROM gestionMenu WHERE id = %s', (id,))
        row = cursor.fetchone()

        if row is None:
            raise DBError("No existe el recurso solicitado")
        
        # Control si el plato ya está registrado en otro menú (validando que no sea el mismo id)
        plato = data["plato"]
        cursor.execute('SELECT * FROM gestionMenu WHERE plato = %s AND id != %s', (plato, id))
        row = cursor.fetchone()

        if row is not None:
            raise DBError("Plato ya registrado")
        
        # Actualización en la BD con los nuevos datos
        precio = data["precio"]
        descripcion = data["descripcion"]
        categoria = data["categoria"]
        cursor.execute(
            'UPDATE gestionMenu SET plato = %s, descripcion = %s, precio = %s, categoria = %s WHERE id = %s',
            (plato, descripcion, precio, categoria, id)
        )
        connection.commit()

        # Recuperar el recurso actualizado
        cursor.execute('SELECT * FROM gestionMenu WHERE id = %s', (id,))
        actualizado = cursor.fetchone()
        cursor.close()
        connection.close()

        return Menu(actualizado).to_json()


    @classmethod
    def delete_menu(cls, id):
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute('DELETE FROM gestionMenu WHERE id = %s', (id,))
        connection.commit()
        rowcount = cursor.rowcount
        cursor.close()
        connection.close()
        if rowcount > 0:
            return {"id elemento eliminado": id}
        
        raise DBError("No existe el recurso solicitado")