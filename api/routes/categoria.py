from api import app
from api.utils.security import token_requerido
from api.models.categoria import Categoria
from flask import jsonify, request

@app.route('/nuevaCategoria/administrador:<int:id_administrador>', methods=['POST'])
@token_requerido('administrador')
def create_categoria(id_administrador):
    data = request.get_json()  # Obtener los datos JSON de la solicitud

    # Verificar si los datos son válidos
    if not data or 'nombre' not in data:
        return jsonify({"message": "Datos inválidos. Se requiere un 'nombre'"}), 400
    
    try:
        # Llamar al método de la clase Categoria para crear la categoría
        categoria = Categoria.create_categoria(data, id_administrador)
        return jsonify(categoria), 201
    except Exception as e:
        return jsonify({"message": e.args[0]}), 400
    


@app.route('/mostrarCategorias/administrador:<int:id_administrador>', methods = ['GET'])
@token_requerido('administrador')
def get_all_categoria(id_administrador):
    try:
        categorias = Categoria.get_all_categoria(id_administrador)
        return jsonify( categorias ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    


@app.route('/categoriaId/categoria:<int:id>/administrador:<int:id_administrador>', methods = ['GET'])
@token_requerido('administrador')
def get_categoria_by_id(id, id_administrador):
    try:
        categoria = Categoria.get_categoria_by_id(id, id_administrador)
        return jsonify( categoria ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400


@app.route('/actualizarCategoria/categoria:<int:id>/administrador:<int:id_administrador>', methods = ['PUT'])
@token_requerido('administrador')
def update_categoria(id, id_administrador):
    data = request.get_json()
    try:
        categoria = Categoria.update_categoria(id, id_administrador, data)
        return jsonify( categoria) , 200
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    


@app.route('/borrarCategoria/categoria:<int:id>/administrador:<int:id_administrador>', methods=['PUT'])
@token_requerido('administrador')
def delete_categoria(id, id_administrador):
    try:
        resultado = Categoria.delete_categoria(id, id_administrador)
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"message": e.args[0]}), 400