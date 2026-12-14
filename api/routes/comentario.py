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



# Ver los comentarios de un plato
@app.route('/platos/<int:id_plato>/comentarios', methods=['GET'])
def get_comentarios_plato(id_plato):
    try:
        return jsonify(Comentario.get_comentarios_plato(id_plato)), 200
    except Exception as e:
        return respuesta_error(e)