from api import app
from api.models.user import User
from flask import jsonify, request
from api.db.db_config import DBError


@app.route('/registerUsuario', methods=['POST'])
def registerUsuario():
    data = request.get_json()
    try:
        user = User.registerUsuario(data)
        return jsonify( user ), 201
    except Exception as e:
        if isinstance(e, DBError):
            info = e.args[0]
            return jsonify(info), info["code"]
        return jsonify( {"message": e.args[0]} ), 400
    

@app.route('/loginUsuario', methods=['POST'])
def userLogin():
    auth = request.authorization
    try:
        user = User.userLogin(auth)
        return jsonify( user ), 200
    except Exception as e:
        if isinstance(e, DBError):
            info = e.args[0]
            return jsonify(info), info["code"]
        return jsonify( {"message": e.args[0]} ), 400
    

@app.route('/desactivarUsuario', methods=['PUT'])
def desactivar_user():
    auth = request.authorization

    try:
        user = User.dar_de_baja(auth)
        return jsonify( user ), 200

    except Exception as e:
        if isinstance(e, DBError):
            info = e.args[0]
            return jsonify(info), info["code"]
        return jsonify( {"message": e.args[0]} ), 400