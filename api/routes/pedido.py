from api import app
from api.models.pedido import Pedido
from flask import jsonify, request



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


@app.route('/actualizarPedido/<int:id>', methods = ['PUT'])
def update_pedidos(id):
    try:
        pedido = Pedido.update_pedidos(id)
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    
@app.route('/cancelarPedido/<int:id>/<int:id_usuario>', methods=['PUT'])
def cancel_pedidos(id, id_usuario):
    try:
        pedido = Pedido.cancel_pedidos(id, id_usuario)
        return jsonify(pedido), 200
    except Exception as e:
        return jsonify({"message": e.args[0]}), 400

    

@app.route('/historialPedidos/<int:id>', methods = ['GET'])
def get_all_historialPedidos(id):
    try:
        pedido = Pedido.get_all_historialPedidos(id)
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400