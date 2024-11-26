from api import app
from api.models.pedido import Pedido
from flask import jsonify, request



@app.route('/nuevoPedido', methods = ['POST'])
def create_pedido():
    data = request.get_json()
    try:
        pedido = Pedido.create_pedido(data)
        return jsonify( pedido) , 201
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    

@app.route('/pedidos', methods = ['GET'])
def get_all_pedidos():
    try:
        pedido = Pedido.get_all_pedidos()
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400


@app.route('/actualizarPedido/<int:id>', methods = ['PUT'])
def update_pedidos(id):
    try:
        pedido = Pedido.update_pedidos(id)
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    

@app.route('/historialPedidos/<int:id>', methods = ['GET'])
def get_all_historialPedidos(id):
    try:
        pedido = Pedido.get_all_historialPedidos(id)
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400