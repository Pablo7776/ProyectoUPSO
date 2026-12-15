from dotenv import load_dotenv

load_dotenv(override=True)

import os
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Clave para firmar los tokens JWT. Se lee del .env; el valor por defecto es solo para desarrollo.
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'clave_de_desarrollo_cambiar_en_el_env_123456')
app.json.ensure_ascii = False  # mostrar tildes y ñ tal cual en las respuestas JSON

@app.route('/')
def test():
    return jsonify({"message" : "test ok"})


import api.routes.administrador
import api.routes.user
import api.routes.categoria
import api.routes.plato
import api.routes.pedido
import api.routes.comercio
import api.routes.comentario
import api.routes.notificacion