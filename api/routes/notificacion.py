from api import app
from api.utils.security import token_requerido
from api.models.notificacion import Notificacion
from api.utils.errores import respuesta_error
from flask import jsonify, request


# Notificaciones del usuario (opcional: ?no_leidas=1 para ver solo las nuevas)
@app.route('/notificaciones/<int:id_usuario>', methods=['GET'])
@token_requerido('usuario')

def get_notificaciones(id_usuario):
    try:
        solo_no_leidas = request.args.get('no_leidas') == '1'
        return jsonify(Notificacion.get_notificaciones(id_usuario, solo_no_leidas)), 200
    except Exception as e:
        return respuesta_error(e)


# Marcar todas las notificaciones del usuario como leídas
@app.route('/notificaciones/<int:id_usuario>/leidas', methods=['PUT'])
@token_requerido('usuario')

def marcar_notificaciones_leidas(id_usuario):
    try:
        return jsonify(Notificacion.marcar_leidas(id_usuario)), 200
    except Exception as e:
        return respuesta_error(e)