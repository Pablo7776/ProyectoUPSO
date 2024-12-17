from api import app
from api.models.comercio import Comercio
from flask import jsonify, request


@app.route('/mostrarComercios', methods = ['GET'])
def get_all_comercios():
    try:
        comercio = Comercio.get_all_comercios()
        return jsonify( comercio ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400