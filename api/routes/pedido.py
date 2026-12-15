from api import app
from api.utils.security import token_requerido
from api.models.pedido import Pedido
from api.utils.errores import respuesta_error
from flask import jsonify, request



@app.route('/pedidos/<int:id_usuario>', methods=['POST'])
@token_requerido('usuario')
def create_pedido(id_usuario):
    try:
        pedido = Pedido.create_pedido(request.get_json(silent=True), id_usuario)
        return jsonify(pedido), 201
    except Exception as e:
        return respuesta_error(e)


@app.route('/pedidos/<int:id_usuario>', methods=['GET'])
@token_requerido('usuario')
def get_all_pedidos(id_usuario):
    try:
        pedidos = Pedido.get_all_pedidos(id_usuario)
        return jsonify(pedidos), 200
    except Exception as e:
        return respuesta_error(e)


@app.route('/pedidos/<int:id_usuario>/<int:id_pedido>', methods = ['GET'])
@token_requerido('usuario')
def get_pedido(id_usuario, id_pedido):
    try:
        pedido = Pedido.get_pedido(id_usuario, id_pedido)
        if pedido is None:
            return jsonify( {"message": "Pedido no encontrado"} ), 404
        return jsonify( pedido ), 200
    except Exception as e:
        return respuesta_error(e)

@app.route('/administradores/<int:id_administrador>/pedidos', methods=['GET'])
@token_requerido('administrador')
def get_pedidos_administrador(id_administrador):
    try:
        estado = request.args.get('estado')  # parámetro opcional: ?estado=pendiente
        pedidos = Pedido.get_pedidos_administrador(id_administrador, estado)
        return jsonify(pedidos), 200
    except Exception as e:
        return respuesta_error(e)

@app.route('/administradores/<int:id_administrador>/pedidos/<int:id_pedido>/estado', methods=['PUT'])
@token_requerido('administrador')
def cambiar_estado_pedido(id_administrador, id_pedido):
    try:
        pedido = Pedido.cambiar_estado(id_administrador, id_pedido, request.get_json(silent=True))
        return jsonify(pedido), 200
    except Exception as e:
        return respuesta_error(e)
    
@app.route('/pedidos/<int:id_usuario>/<int:id_pedido>', methods=['PUT'])
@token_requerido('usuario')
def update_pedido(id_usuario, id_pedido):
    try:
        pedido = Pedido.update_pedido(id_usuario, id_pedido, request.get_json(silent=True))
        return jsonify(pedido), 200
    except Exception as e:
        return respuesta_error(e)


@app.route('/pedidos/<int:id_usuario>/<int:id_pedido>/cancelar', methods=['PUT'])
@token_requerido('usuario')
def cancel_pedido(id_usuario, id_pedido):
    try:
        pedido = Pedido.cancel_pedido(id_usuario, id_pedido)
        return jsonify(pedido), 200
    except Exception as e:
        return respuesta_error(e)

    

@app.route('/pedidos/<int:id_usuario>/historial', methods=['GET'])
@token_requerido('usuario')
def get_historial(id_usuario):
    try:
        pedidos = Pedido.get_historial(id_usuario)
        return jsonify(pedidos), 200
    except Exception as e:
        return respuesta_error(e)




@app.route('/pedidos/<int:id_usuario>/<int:id_pedido>/pagar', methods=['PUT'])
@token_requerido('usuario')
def pagar_pedido(id_usuario, id_pedido):
    try:
        pedido = Pedido.pagar_pedido(id_usuario, id_pedido, request.get_json(silent=True))
        return jsonify(pedido), 200
    except Exception as e:
        return respuesta_error(e)