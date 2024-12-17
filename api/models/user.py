from api.db.db_config import get_db_connection, DBError
from werkzeug.security import generate_password_hash, check_password_hash  # Para manejo de hash de contraseñas
import jwt
import datetime
from api import app

app.config['SECRET_KEY'] = "clave_app"  # Se recomienda usar variables de entorno para SECRET_KEY

class User():
    schema = {
        "nombre": str,
        "email": str,
        "direccion": str,
        "contrasena": str
    }

    @classmethod
    def validate(cls, data):    
        print (data)
        if data is None or type(data) != dict:
            print("error en el diccionario")
            return False
        for key in cls.schema:
            if key not in data:
                print("error en key")
                return False
            if type(data[key]) != cls.schema[key]:
                print("error en type")
                return False
            return True

    def __init__(self, data):
        self._id_usuario = data[0]
        self._nombre = data[1]
        self._email = data[2]
        self._direccion = data[3]
        self._contrasena = data[4]
        self._activo = data[5]

    def to_json(self):
        return {
            "id_usuario": self._id_usuario,
            "nombre": self._nombre,
            "email": self._email,
            "direccion": self._direccion,
            "contrasena": self._contrasena,
            "activo": self._activo
        }

    @classmethod
    def registerUsuario(cls, data):
        if not cls.validate(data):
            raise DBError({"message": "Campos/valores inválidos", "code": 400})

        nombre = data["nombre"]
        email = data["email"]
        direccion = data["direccion"]
        contrasena = data["contrasena"]



        connection = get_db_connection()
        cursor = connection.cursor()
        # Verificar si el email ya existe
        cursor.execute('SELECT id_usuario FROM Usuarios WHERE email = %s', (email,))
        row = cursor.fetchone()

        if row is not None:
            raise DBError({"message": "Ya existe un usuario con ese email", "code": 400})

        # Generar hash de la contraseña
        hashed_password = generate_password_hash(contrasena, method='pbkdf2:sha256')

        # Insertar el nuevo usuario
        cursor.execute(
            'INSERT INTO Usuarios (nombre, email, direccion, contrasena) VALUES (%s, %s, %s, %s)',
            (nombre, email, direccion, hashed_password)
        )
        connection.commit()

        # Obtener el ID del nuevo usuario
        cursor.execute('SELECT LAST_INSERT_ID()')
        row = cursor.fetchone()
        id_usuario = row[0]

        # Recuperar el usuario creado
        cursor.execute('SELECT * FROM Usuarios WHERE id_usuario = %s', (id_usuario,))
        nuevo = cursor.fetchone()
        cursor.close()
        connection.close()
        return User(nuevo).to_json()

    @classmethod
    def userLogin(cls, auth):
        if not auth or not auth.username or not auth.password:
            raise DBError({"message": "No autorizado", "code": 401})

        connection = get_db_connection()
        cursor = connection.cursor()
        # Buscar usuario por email
        cursor.execute('SELECT id_usuario, nombre, email, direccion, contrasena FROM Usuarios WHERE email = %s', (auth.username,))
        row = cursor.fetchone()

        if not row or not check_password_hash(row[4], auth.password):  # row[4] es la contraseña hasheada
            raise DBError({"message": "No autorizado", "code": 401})

        # Generar token JWT
        exp_timestamp = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=60)).timestamp()
        token = jwt.encode({
            'nombre': row[1],
            'id_usuario': row[0],
            'direccion': row[3],
            'exp': exp_timestamp
        }, app.config['SECRET_KEY'], algorithm="HS256")

        cursor.close()
        connection.close()

        return {"token": token, "nombre": row[1], "email": row[2], "direccion": row[3], "id_usuario": row[0]}


    @classmethod
    def dar_de_baja(cls, auth):
        if not auth or not auth.username or not auth.password:
            raise DBError({"message": "No autorizado", "code": 401})
        
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Verificar si el administrador existe y está activo
            cursor.execute('SELECT activo FROM Usuarios WHERE email = %s AND activo = 1', (auth.username,))
            row = cursor.fetchone()

            if not row:
                raise DBError({"message": "Usuario no encontrado", "code": 404})

            if row[0] == 0:  # Ya está inactivo
                raise DBError({"message": "El usuario ya está dado de baja", "code": 400})

            # Actualizar el estado activo a 0
            cursor.execute('UPDATE Usuarios SET activo = 0 WHERE email = %s', (auth.username,))
            connection.commit()

        finally:
            cursor.close()
            connection.close()