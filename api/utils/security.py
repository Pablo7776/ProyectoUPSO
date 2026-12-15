from flask import request, jsonify, g
import jwt
from functools import wraps
from api import app


def token_requerido(rol):
    """
    Decorador que protege una ruta.
    - La solicitud debe traer la cabecera 'x-access-token' con el token del login.
    - El token debe ser válido, no estar vencido y tener el rol indicado
      ('usuario' o 'administrador').
    - Si la ruta tiene el id de la cuenta (id_usuario o id_administrador),
      tiene que coincidir con el id del token: nadie accede a datos de otra cuenta.
    Si todo está bien, deja el id del token en g.id_token para que la ruta lo use.
    """
    campo_id = 'id_usuario' if rol == 'usuario' else 'id_administrador'

    def decorador(func):
        @wraps(func)
        def envoltura(*args, **kwargs):
            token = request.headers.get('x-access-token')
            if not token:
                return jsonify({"message": "Falta el token"}), 401

            try:
                datos = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            except jwt.ExpiredSignatureError:
                return jsonify({"message": "La sesión venció, volvé a iniciar sesión"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"message": "Token inválido"}), 401

            if datos.get('rol') != rol:
                return jsonify({"message": "No tenés permiso para esta acción"}), 403

            id_token = datos[campo_id]
            if campo_id in kwargs and kwargs[campo_id] != id_token:
                return jsonify({"message": "No podés acceder a datos de otra cuenta"}), 403

            g.id_token = id_token
            return func(*args, **kwargs)
        return envoltura
    return decorador