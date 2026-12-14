from api import app
from api.models.comentario import Comentario
from api.utils.errores import respuesta_error
from flask import jsonify, request


# Dejar un comentario y una calificación sobre un plato
@app.route('/platos/<int:id_plato>/comentarios', methods=['POST'])
def create_comentario(id_plato):
    try:
        comentario = Comentario.create_comentario(id_plato, request.get_json(silent=True))
        return jsonify(comentario), 201
    except Exception as e:
        return respuesta_error(e)