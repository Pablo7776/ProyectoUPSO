from api import app
from api.models.comentario import Comentario
from api.utils.errores import respuesta_error
from api.utils.security import token_requerido
from flask import jsonify, request, g


# Dejar un comentario y una calificación sobre un plato
@app.route('/platos/<int:id_plato>/comentarios', methods=['POST'])
@token_requerido('usuario')
def create_comentario(id_plato):
    try:
        data = request.get_json(silent=True)
        if isinstance(data, dict):
            data["id_usuario"] = g.id_token  # el autor es siempre el dueño del token
        comentario = Comentario.create_comentario(id_plato, data)
        return jsonify(comentario), 201
    except Exception as e:
        return respuesta_error(e)



# Ver los comentarios de un plato (público: no necesita token)
@app.route('/platos/<int:id_plato>/comentarios', methods=['GET'])
def get_comentarios_plato(id_plato):
    try:
        return jsonify(Comentario.get_comentarios_plato(id_plato)), 200
    except Exception as e:
        return respuesta_error(e)