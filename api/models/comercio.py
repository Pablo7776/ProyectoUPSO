from api.db.db_config import get_db_connection, DBError

class Comercio:
    schema = {
        "nombre_del_comercio": str,
        "descripcion": str,
        "imagen": (str, type(None)),  # Puede ser una cadena o None
        "direccion": str,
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
        # Mapeo de campos con la tabla Administradores
        self._id_administrador = data[0]          # id_administrador
        self._nombre_del_comercio = data[1]       # nombre_del_comercio
        self._imagen = data[2]                    # imagen
        self._descripcion = data[3]               # descripcion
        self._direccion = data[4] 
        self._nombre = data[5]                  # direccion
        self._email = data[6]  
        self._contrasena = data[7]  
        self._suma_calificaciones = data[8]       # suma_calificaciones
        self._cantidad_de_votantes = data[9] 
        self._activo = data[10]       # cantidad_de_votantes

    # Conversión a objeto JSON
    def to_json(self):
        calificacion_promedio = (
            self._suma_calificaciones / self._cantidad_de_votantes
            if self._cantidad_de_votantes > 0
            else None
        )
        return {
            "nombre_del_comercio": self._nombre_del_comercio,
            "descripcion": self._descripcion,
            "imagen": self._imagen,
            "direccion": self._direccion,
            "calificacion_promedio": calificacion_promedio
        }
    


    @classmethod
    def get_all_comercios(cls):
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # 
            cursor.execute('SELECT * FROM Administradores WHERE activo = 1', ())
            data = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

        if len(data) > 0:
            lista = []
            for fila in data:
                objeto = Comercio(fila).to_json()
                lista.append(objeto)
            return lista

        raise DBError("No existe el recurso solicitado")
