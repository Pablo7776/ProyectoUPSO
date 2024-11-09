from api.db.db_config import get_db_connection, DBError

class Menu():
    schema = {
        "menu": str,
        "descripcion" : str,
        "precio" : int
    }

    @classmethod
    def validate(cls,data):
        if data == None or type(data) != dict:
            return False
        # Control: data contiene todas las claves?
        for key in Menu.schema: # EL PROFE CAMBIA PERSON.SCHEMA POR CLS.SCHEMA
            if key not in data:
                return False
            # Control: cada valor es del tipo correcto?
            if type(data[key]) != Menu.schema[key]:
                return False
        return True

    # Constructor base (se tiene en cuenta el orden de las columnas en la base de datos!)
    def __init__(self, data):
        self._id = data[0]
        self._menu = data[1]
        self._descripcion = data[2]
        self._precio = data[3]

    # Conversión a objeto JSON
    def to_json(self):
        return {
            "id": self._id,
            "menu": self._menu,
            "descripcion": self._descripcion,
            "precio": self._precio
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
                print("hola")
                objeto = Menu(fila).to_json()
                lista.append(objeto)
            return lista
        
        raise DBError("No existe el recurso solicitado")