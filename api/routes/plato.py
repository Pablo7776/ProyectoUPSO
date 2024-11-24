from api import app
from api.models.plato import Plato
from flask import jsonify, request



@app.route('/nuevoPlato', methods = ['POST'])
def create_plato():
    data = request.get_json()
    try:
        menu = Plato.create_plato(data)
        return jsonify( menu) , 201
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    


@app.route('/platos', methods = ['GET'])
def get_all_platos():
    try:
        menus = Plato.get_all_platos()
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