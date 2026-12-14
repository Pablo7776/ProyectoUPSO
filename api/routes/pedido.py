from api import app
from api.models.pedido import Pedido
from api.db.db_config import DBError
from flask import jsonify, request


def respuesta_error(e):
    """
    Convierte una excepción en una respuesta JSON con el código HTTP correcto.
    - DBError({"message": ..., "code": ...}) -> usa ese código (404, 409, ...)
    - DBError("texto")                      -> 400 (datos inválidos)
    - cualquier otro error                  -> 500 (falla del servidor)
    """
    if isinstance(e, DBError):
        info = e.args[0]
        if isinstance(info, dict):
            return jsonify({"message": info["message"]}), info["code"]
        return jsonify({"message": info}), 400
    return jsonify({"message": str(e)}), 500


@app.route('/nuevoPedido/<int:id_usuario>', methods = ['POST'])
def create_pedido(id_usuario):
    data = request.get_json()
    try:
        pedido = Pedido.create_pedido(data, id_usuario)
        return jsonify( pedido) , 201
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    

@app.route('/pedidos/<int:id_usuario>', methods = ['GET'])
def get_all_pedidos(id_usuario):
    try:
        pedidos = Pedido.get_all_pedidos(id_usuario)
        return jsonify( pedidos ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 500


@app.route('/pedidos/<int:id_usuario>/<int:id_pedido>', methods = ['GET'])
def get_pedido(id_usuario, id_pedido):
    try:
        pedido = Pedido.get_pedido(id_usuario, id_pedido)
        if pedido is None:
            return jsonify( {"message": "Pedido no encontrado"} ), 404
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 500

@app.route('/administradores/<int:id_administrador>/pedidos', methods=['GET'])
def get_pedidos_administrador(id_administrador):
    try:
        estado = request.args.get('estado')  # parámetro opcional: ?estado=pendiente
        pedidos = Pedido.get_pedidos_administrador(id_administrador, estado)
        return jsonify(pedidos), 200
    except Exception as e:
        return respuesta_error(e)

@app.route('/administradores/<int:id_administrador>/pedidos/<int:id_pedido>/estado', methods=['PUT'])
def cambiar_estado_pedido(id_administrador, id_pedido):
    try:
        pedido = Pedido.cambiar_estado(id_administrador, id_pedido, request.get_json(silent=True))
        return jsonify(pedido), 200
    except Exception as e:
        return respuesta_error(e)
    
@app.route('/pedidos/<int:id_usuario>/<int:id_pedido>', methods=['PUT'])
def update_pedido(id_usuario, id_pedido):
    try:
        pedido = Pedido.update_pedido(id_usuario, id_pedido, request.get_json(silent=True))
        return jsonify(pedido), 200
    except Exception as e:
        return respuesta_error(e)


@app.route('/pedidos/<int:id_usuario>/<int:id_pedido>/cancelar', methods=['PUT'])
def cancel_pedido(id_usuario, id_pedido):
    try:
        pedido = Pedido.cancel_pedido(id_usuario, id_pedido)
        return jsonify(pedido), 200
    except Exception as e:
        return respuesta_error(e)

    

@app.route('/historialPedidos/<int:id>', methods = ['GET'])
def get_all_historialPedidos(id):
    try:
        pedido = Pedido.get_all_historialPedidos(id)
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400