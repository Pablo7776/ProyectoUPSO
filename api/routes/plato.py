from api import app
from api.models.plato import Plato
from flask import jsonify, request
from api.utils.security import token_requerido
from api.db.db_config import DBError


# Menú público de un comercio, agrupado por categoría
@app.route('/comercios/<int:id_administrador>/menu', methods=['GET'])
def get_menu(id_administrador):
    try:
        return jsonify(Plato.get_menu(id_administrador)), 200
    except Exception as e:
        if isinstance(e, DBError) and isinstance(e.args[0], dict):
            return jsonify({"message": e.args[0]["message"]}), e.args[0]["code"]
        return jsonify({"message": str(e)}), 500

# Lista pública de platos de un comercio (sin agrupar)
@app.route('/platos/platosdeladministrador:<int:id_administrador>', methods = ['GET'])
def obtener_todos_los_platos_de_un_administrador(id_administrador):
    try:
        menus = Plato.get_all_platos_usuarios(id_administrador)
        return jsonify( menus ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400

#para administradores

@app.route('/nuevoPlato/administrador:<int:id_administrador>', methods = ['POST'])
@token_requerido('administrador')
def create_plato(id_administrador):
    data = request.get_json()
    try:
        menu = Plato.create_plato(data, id_administrador)
        return jsonify( menu) , 201
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    


@app.route('/platos/administrador:<int:id_administrador>', methods = ['GET'])
@token_requerido('administrador')
def get_all_platos(id_administrador):
    try:
        menus = Plato.get_all_platos(id_administrador)
        return jsonify( menus ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    

@app.route('/plato/plato:<int:id>/administrador:<int:id_administrador>', methods = ['GET'])
@token_requerido('administrador')
def get_plato_by_id(id, id_administrador):
    try:
        menu = Plato.get_plato_by_id(id, id_administrador)
        return jsonify( menu ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    

@app.route('/actualizarPlato/plato:<int:id>/administrador:<int:id_administrador>', methods=['PUT'])
@token_requerido('administrador')
def update_plato(id, id_administrador):
    data = request.get_json()
    try:
        # Llamar al método para actualizar el plato con el id y el id_usuario
        updated_plato = Plato.update_plato(id, id_administrador, data)
        return jsonify(updated_plato), 200
    except Exception as e:
        return jsonify({"message": e.args[0]}), 400
    


@app.route('/borrarPlato/plato:<int:id>/administrador:<int:id_administrador>', methods=['PUT'])
@token_requerido('administrador')
def delete_plato(id, id_administrador):
    try:
        deleted_plato = Plato.delete_plato(id, id_administrador)
        return jsonify(deleted_plato), 200
    except Exception as e:
        return jsonify({"message": e.args[0]}), 400