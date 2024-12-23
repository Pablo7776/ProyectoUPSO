from api import app
from api.models.pedidoAdministrador import PedidoAdministrador
from flask import jsonify, request


@app.route('/vistaDePedidosParaAdministrador/administrador:<int:id_administrador>', methods = ['GET'])
def get_all_pedidosAdministrador(id_administrador):
    try:
        pedido = PedidoAdministrador.get_all_pedidosAdministrador(id_administrador)
        return jsonify( pedido ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400