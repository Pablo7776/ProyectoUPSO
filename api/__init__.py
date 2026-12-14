from dotenv import load_dotenv

load_dotenv(override=True)

from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/')
def test():
    return jsonify({"message" : "test ok"})


import api.routes.administrador
import api.routes.user
import api.routes.categoria
import api.routes.plato
import api.routes.pedido
import api.routes.comercio
