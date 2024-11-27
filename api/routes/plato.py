from api import app
from api.models.plato import Plato
from flask import jsonify, request
from api.utils.security import token_required



@app.route('/nuevoPlato/<int:id_usuario>', methods = ['POST'])
def create_plato(id_usuario):
    data = request.get_json()
    try:
        menu = Plato.create_plato(data, id_usuario)
        return jsonify( menu) , 201
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    


@app.route('/platos/<int:id_usuario>', methods = ['GET'])
#@token_required
def get_all_platos(id_usuario):
    try:
        menus = Plato.get_all_platos(id_usuario)
        return jsonify( menus ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    

@app.route('/plato/<int:id>', methods = ['GET'])
def get_plato_by_id(id):
    try:
        menu = Plato.get_plato_by_id(id)
        return jsonify( menu ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    

@app.route('/actualizarPlato/<int:id>', methods = ['PUT'])
def update_plato(id):
    data = request.get_json()
    try:
        person = Plato.update_plato(id, data)
        return jsonify( person) , 200
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    


@app.route('/borrarPlato/<int:id>', methods = ['DELETE'])
def delete_plato(id):
    try:
        person = Plato.delete_plato(id)
        return jsonify( person) , 200
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400