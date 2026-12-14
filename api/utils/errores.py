from flask import jsonify
from api.db.db_config import DBError


def respuesta_error(e):
    """
    Convierte una excepción en una respuesta JSON con el código HTTP correcto.
    - DBError({"message": ..., "code": ...}) -> usa ese código (404, 409, ...)
    - DBError("texto")                      -> 400 (datos inválidos)
    - cualquier otro error                  -> 500 (falla del servidor)
    """
    if isinstance(e, DBError):
        info = e.args[0]
        if isinstance(info, dict):
            return jsonify({"message": info["message"]}), info["code"]
        return jsonify({"message": info}), 400
    return jsonify({"message": str(e)}), 500