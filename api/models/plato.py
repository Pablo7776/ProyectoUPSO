from api.db.db_config import get_db_connection, DBError

class Plato:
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
        self._id_admin = data[6]
        self._suma_calificaciones = float(data[7]) if data[7] is not None else 0
        self._cantidad_de_votantes = int(data[8]) if data[8] is not None else 0
        self._activo = data[9]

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
            "id_administrador": self._id_admin,
            "calificacion_promedio": promedio,
            "activo": self._activo
        }

    @classmethod
    def create_plato(cls, data, id_administrador):
        # Validar la entrada antes de interactuar con la base de datos
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Controlar si el plato ya está registrado (por nombre y administrador)
            nombre = data["nombre"]
            cursor.execute('SELECT * FROM Platos WHERE nombre = %s AND id_administrador = %s AND activo = 1', (nombre, id_administrador))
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
                INSERT INTO Platos (nombre, descripcion, precio, imagen, id_categoria, id_administrador, suma_calificaciones, cantidad_de_votantes, activo) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 1)
                ''',
                (nombre, descripcion, precio, imagen, id_categoria, id_administrador, 0, 0)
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
    def get_all_platos(cls, id_administrador):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Consultar solo los platos activos para el usuario especificado
            cursor.execute('SELECT * FROM Platos WHERE id_administrador = %s AND activo = 1', (id_administrador,))
            data = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

        if len(data) > 0:
            lista = []
            for fila in data:
                objeto = Plato(fila).to_json()
                lista.append(objeto)
            return lista

        raise DBError("No existe el recurso solicitado")
    


    
    
    @classmethod
    def get_plato_by_id(cls, id, id_administrador):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Consultar solo el plato activo por ID
            cursor.execute('SELECT * FROM Platos WHERE id_plato = %s AND id_administrador = %s AND activo = 1', (id, id_administrador))
            data = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

        if len(data) > 0:
            return Plato(data[0]).to_json()

        raise DBError("No existe el recurso solicitado")

    


    @classmethod
    def update_plato(cls, id, id_administrador, data):
        if not cls.validate(data):
            raise DBError("Campos/valores inválidos")
        
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Verificar si el recurso existe, está activo y pertenece al administrador
            cursor.execute('SELECT * FROM Platos WHERE id_plato = %s AND id_administrador = %s AND activo = 1', (id, id_administrador))
            row = cursor.fetchone()

            if row is None:
                raise DBError("No existe el recurso solicitado, está inactivo o no tienes permisos para modificarlo")
            
            # Verificar si el nombre del plato ya está registrado por otro plato del mismo usuario
            nombre = data["nombre"]
            cursor.execute(
                '''
                SELECT * FROM Platos 
                WHERE nombre = %s AND id_plato != %s AND id_administrador = %s AND activo = 1
                ''', 
                (nombre, id, id_administrador)
            )
            row = cursor.fetchone()

            if row is not None:
                raise DBError("Plato ya registrado con ese nombre por el mismo administrador")
            
            # Actualizar los datos en la base de datos
            descripcion = data["descripcion"]
            precio = data["precio"]
            imagen = data["imagen"]
            id_categoria = data["id_categoria"]
            cursor.execute(
                '''
                UPDATE Platos 
                SET nombre = %s, descripcion = %s, precio = %s, imagen = %s, id_categoria = %s 
                WHERE id_plato = %s AND id_administrador = %s AND activo = 1
                ''',
                (nombre, descripcion, precio, imagen, id_categoria, id, id_administrador)
            )
            connection.commit()

            # Recuperar el recurso actualizado
            cursor.execute('SELECT * FROM Platos WHERE id_plato = %s AND id_administrador = %s AND activo = 1', (id, id_administrador))
            actualizado = cursor.fetchone()

        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al actualizar el plato: {str(e)}")
        finally:
            cursor.close()
            connection.close()

        return Plato(actualizado).to_json()

    @classmethod
    def delete_plato(cls, id, id_administrador):
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            cursor.execute('UPDATE Platos SET activo = 0 WHERE id_plato = %s AND id_administrador = %s', (id, id_administrador))
            connection.commit()

            rowcount = cursor.rowcount
        except Exception as e:
            connection.rollback()
            raise DBError(f"Error al eliminar el plato: {str(e)}")
        finally:
            cursor.close()
            connection.close()

        if rowcount > 0:
            return {"id elemento eliminado": id}

        raise DBError("No existe el recurso solicitado o ya está inactivo")
    

    #|||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||
    # para USUARIOS
    #|||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||


    @classmethod
    def get_all_platos_usuarios(cls, id_administrador):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Consultar solo los platos activos para el usuario especificado
            cursor.execute('SELECT * FROM Platos WHERE activo = 1 AND id_administrador = %s', (id_administrador,))
            data = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

        if len(data) > 0:
            lista = []
            for fila in data:
                objeto = Plato(fila).to_json()
                lista.append(objeto)
            return lista

        raise DBError("No existe el recurso solicitado")

    @classmethod
    def get_menu(cls, id_administrador):
        """
        Menú público de un comercio: sus datos y sus platos activos
        agrupados por categoría.
        """
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # 1) Datos del comercio (solo si está activo)
            cursor.execute(
                '''SELECT nombre_del_comercio, descripcion, direccion, imagen
                   FROM Administradores WHERE id_administrador = %s AND activo = 1''',
                (id_administrador,)
            )
            comercio = cursor.fetchone()
            if comercio is None:
                raise DBError({"message": "Comercio no encontrado", "code": 404})

            # 2) Platos activos, con el nombre de su categoría.
            #    Las 10 primeras columnas están en el orden que espera el constructor de Plato.
            cursor.execute(
                '''SELECT p.id_plato, p.nombre, p.descripcion, p.precio, p.imagen,
                          p.id_categoria, p.id_administrador, p.suma_calificaciones,
                          p.cantidad_de_votantes, p.activo,
                          c.nombre
                   FROM Platos p
                   JOIN Categorias c ON c.id_categoria = p.id_categoria
                   WHERE p.id_administrador = %s AND p.activo = 1 AND c.activo = 1
                   ORDER BY c.nombre, p.nombre''',
                (id_administrador,)
            )
            filas = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

        # 3) Agrupar los platos por categoría
        categorias = {}
        for fila in filas:
            id_categoria = fila[5]
            if id_categoria not in categorias:
                categorias[id_categoria] = {
                    "id_categoria": id_categoria,
                    "nombre": fila[10],
                    "platos": []
                }
            categorias[id_categoria]["platos"].append(Plato(fila[:10]).to_json())

        return {
            "id_administrador": id_administrador,
            "nombre_del_comercio": comercio[0],
            "descripcion": comercio[1],
            "direccion": comercio[2],
            "imagen": comercio[3],
            "categorias": list(categorias.values())
        }