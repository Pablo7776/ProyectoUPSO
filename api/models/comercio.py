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

    # Constructor base: recibe las columnas en el orden del SELECT de get_all_comercios
    def __init__(self, data):
        self._id_administrador = data[0]
        self._nombre_del_comercio = data[1]
        self._imagen = data[2]
        self._descripcion = data[3]
        self._direccion = data[4]
        self._suma_calificaciones = float(data[5])
        self._cantidad_de_votantes = data[6]

    # Conversión a objeto JSON
    def to_json(self):
        calificacion_promedio = (
            self._suma_calificaciones / self._cantidad_de_votantes
            if self._cantidad_de_votantes > 0
            else None
        )
        return {
            "id_administrador": self._id_administrador,
            "nombre_del_comercio": self._nombre_del_comercio,
            "descripcion": self._descripcion,
            "imagen": self._imagen,
            "direccion": self._direccion,
            "calificacion_promedio": calificacion_promedio
        }
    


    @classmethod
    def get_all_comercios(cls):
        """Lista de comercios activos. Si no hay ninguno, devuelve una lista vacía."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                '''SELECT id_administrador, nombre_del_comercio, imagen, descripcion, direccion,
                          suma_calificaciones, cantidad_de_votantes
                   FROM Administradores WHERE activo = 1'''
            )
            return [Comercio(fila).to_json() for fila in cursor.fetchall()]
        finally:
            cursor.close()
            conn.close()
