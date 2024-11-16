from api import app
from api.models.menu import Menu
from flask import jsonify, request

@app.route('/menu/<int:id>', methods = ['GET'])
def get_menu_by_id(id):
    try:
        menu = Menu.get_menu_by_id(id)
        return jsonify( menu ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    
@app.route('/menus', methods = ['GET'])
def get_all_menus():
    try:
        menus = Menu.get_all_menus()
        return jsonify( menus ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    
@app.route('/menuNuevo', methods = ['POST'])
def create_menu():
    data = request.get_json()
    try:
        menu = Menu.create_menu(data)
        return jsonify( menu) , 201
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    

@app.route('/actualizarMenu/<int:id>', methods = ['PUT'])
def update_menu(id):
    data = request.get_json()
    try:
        person = Menu.update_menu(id, data)
        return jsonify( person) , 200
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    

@app.route('/borrarMenu/<int:id>', methods = ['DELETE'])
def delete_person(id):
    try:
        person = Menu.delete_menu(id)
        return jsonify( person) , 200
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400