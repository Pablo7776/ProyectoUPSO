# from api import app
# from api.models.categoria import Categoria
# from flask import jsonify, request



# @app.route('/nuevaCategoria', methods = ['POST'])
# def create_categoria():
#     data = request.get_json()
#     try:
#         menu = Categoria.create_categoria(data)
#         return jsonify( menu) , 201
#     except Exception as e:
#         return jsonify( {"message" : e.args[0]}), 400


from api import app
from api.models.categoria import Categoria
from flask import jsonify, request

@app.route('/nuevaCategoria', methods=['POST'])
def create_categoria():
    data = request.get_json()  # Obtener los datos JSON de la solicitud

    # Verificar si los datos son válidos
    if not data or 'nombre' not in data:
        return jsonify({"message": "Datos inválidos. Se requiere un 'nombre'"}), 400
    
    try:
        # Llamar al método de la clase Categoria para crear la categoría
        categoria = Categoria.create_categoria(data)
        return jsonify(categoria), 201
    except Exception as e:
        return jsonify({"message": e.args[0]}), 400
    


@app.route('/mostrarCategorias', methods = ['GET'])
def get_all_categoria():
    try:
        categorias = Categoria.get_all_categoria()
        return jsonify( categorias ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400
    


@app.route('/categoriaId/<int:id>', methods = ['GET'])
def get_categoria_by_id(id):
    try:
        categoria = Categoria.get_categoria_by_id(id)
        return jsonify( categoria ), 200
    except Exception as e:
        return jsonify( {"message": e.args[0]} ), 400


@app.route('/actualizarCategoria/<int:id>', methods = ['PUT'])
def update_categoria(id):
    data = request.get_json()
    try:
        categoria = Categoria.update_categoria(id, data)
        return jsonify( categoria) , 200
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400
    


@app.route('/borrarCategoria/<int:id>', methods = ['DELETE'])
def delete_categoria(id):
    try:
        person = Categoria.delete_categoria(id)
        return jsonify( person) , 200
    except Exception as e:
        return jsonify( {"message" : e.args[0]}), 400



