from api import app
from api.models.menu import Menu
from flask import jsonify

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