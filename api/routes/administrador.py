from api import app
from api.models.administrador import Administrador
from flask import jsonify, request
from api.db.db_config import DBError


@app.route('/registerAdministrador', methods=['POST'])
def registerAdministrador():
    data = request.get_json()
    try:
        user = Administrador.registerAdministrador(data)
        return jsonify( user ), 201
    except Exception as e:
        if isinstance(e, DBError):
            info = e.args[0]
            return jsonify(info), info["code"]
        return jsonify( {"message": e.args[0]} ), 400


@app.route('/loginAdministrador', methods=['POST'])
def login_administrador():
    auth = request.authorization
    try:
        user = Administrador.login_administrador(auth)
        return jsonify( user ), 200
    except Exception as e:
        if isinstance(e, DBError):
            info = e.args[0]
            return jsonify(info), info["code"]
        return jsonify( {"message": e.args[0]} ), 400
    
@app.route('/desactivarAdministrador', methods=['PUT'])
def desactivar_administrador():
    auth = request.authorization

    try:
        user = Administrador.dar_de_baja(auth)
        return jsonify( user ), 200

    except Exception as e:
        if isinstance(e, DBError):
            info = e.args[0]
            return jsonify(info), info["code"]
        return jsonify( {"message": e.args[0]} ), 400
