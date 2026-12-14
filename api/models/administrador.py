from api.db.db_config import get_db_connection, DBError
from werkzeug.security import generate_password_hash, check_password_hash  # Para manejo de hash de contraseñas
import jwt
import datetime
from api import app

app.config['SECRET_KEY'] = "clave_app"  # Se recomienda usar variables de entorno para SECRET_KEY

class Administrador:
    schema = {
        "nombre": str,
        "email": str,
        "contrasena": str,
        "nombre_del_comercio": str,
        "direccion": str,
        "imagen": str,
        "descripcion": str,
    }

    @classmethod
    def validate(cls, data):
        if data is None or type(data) != dict:
            return False
        for key in cls.schema:
            if key not in data or type(data[key]) != cls.schema[key]:
                return False
        return True

    def __init__(self, data):
        self._id_administrador = data[0]
        self._nombre = data[1]
        self._email = data[2]
        self._nombre_del_comercio = data[3]
        self._direccion = data[4]
        self._imagen = data[5]
        self._descripcion = data[6]
        self._activo = data[7]

    def to_json(self):
        return {
            "id_administrador": self._id_administrador,
            "nombre": self._nombre,
            "email": self._email,
            "nombre_del_comercio": self._nombre_del_comercio,
            "direccion": self._direccion,
            "imagen": self._imagen,
            "descripcion": self._descripcion,
            "activo": self._activo,
        }

    @classmethod
    def registerAdministrador(cls, data):
        if not cls.validate(data):
            raise DBError({"message": "Campos/valores inválidos", "code": 400})

        nombre = data["nombre"]
        email = data["email"]
        contrasena = data["contrasena"]
        nombre_del_comercio = data["nombre_del_comercio"]
        direccion = data["direccion"]
        imagen = data.get("imagen", None)  # Campo opcional
        descripcion = data.get("descripcion", None)  # Campo opcional

        connection = get_db_connection()
        cursor = connection.cursor()

        # Verificar si el email ya existe
        cursor.execute('SELECT id_administrador FROM Administradores WHERE email = %s', (email,))
        row = cursor.fetchone()

        if row is not None:
            raise DBError({"message": "Ya existe un administrador con ese email", "code": 400})

        # Generar hash de la contraseña
        hashed_password = generate_password_hash(contrasena, method='pbkdf2:sha256')

        # Insertar el nuevo administrador
        cursor.execute(
            '''INSERT INTO Administradores 
               (nombre, email, contrasena, nombre_del_comercio, direccion, imagen, descripcion, activo)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''',  # 1 para "activo"
            (nombre, email, hashed_password, nombre_del_comercio, direccion, imagen, descripcion, True)
        )
        connection.commit()

        # Obtener el ID del nuevo administrador
        cursor.execute('SELECT LAST_INSERT_ID()')
        row = cursor.fetchone()
        id_administrador = row[0]

        # Recuperar el administrador creado
        cursor.execute(
            '''SELECT id_administrador, nombre, email, nombre_del_comercio, direccion, imagen, descripcion, activo
               FROM Administradores WHERE id_administrador = %s''',
            (id_administrador,)
        )
        nuevo = cursor.fetchone()
        cursor.close()
        connection.close()
        return Administrador(nuevo).to_json()



    @classmethod
    def login_administrador(cls, auth):
        if not auth or not auth.username or not auth.password:
            raise DBError({"message": "No autorizado", "code": 401})

        connection = get_db_connection()
        cursor = connection.cursor()

        # Buscar administrador por email, verificando que esté activo
        cursor.execute(
            '''SELECT id_administrador, nombre, email, contrasena, nombre_del_comercio, direccion, imagen, descripcion, activo 
               FROM Administradores 
               WHERE email = %s AND activo = 1''',  # Solo administradores activos
            (auth.username,)
        )
        row = cursor.fetchone()

        if not row or not check_password_hash(row[3], auth.password):  # row[3] es la contraseña hasheada
            raise DBError({"message": "No autorizado", "code": 401})

        # Generar token JWT
        exp_timestamp = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=60)).timestamp()
        token = jwt.encode({
            'nombre': row[1],
            'id_administrador': row[0],
            'exp': exp_timestamp
        }, app.config['SECRET_KEY'], algorithm="HS256")

        cursor.close()
        connection.close()

        return {
            "token": token,
            "nombre": row[1],
            "email": row[2],
            "id_administrador": row[0],
            "nombre_del_comercio": row[4],
            "direccion": row[5],
            "imagen": row[6],
            "descripcion": row[7],
            "activo": row[8]
        }



    @classmethod
    def dar_de_baja(cls, auth):
        """Baja lógica: pide email y contraseña (Basic Auth) y pone activo = 0."""
        if not auth or not auth.username or not auth.password:
            raise DBError({"message": "No autorizado", "code": 401})

        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute('SELECT contrasena FROM Administradores WHERE email = %s AND activo = 1', (auth.username,))
            row = cursor.fetchone()
            if not row or not check_password_hash(row[0], auth.password):
                raise DBError({"message": "No autorizado", "code": 401})

            cursor.execute('UPDATE Administradores SET activo = 0 WHERE email = %s', (auth.username,))
            connection.commit()
            return {"message": "Administrador dado de baja"}
        finally:
            cursor.close()
            connection.close()