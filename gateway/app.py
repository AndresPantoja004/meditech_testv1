from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

ORQUESTADOR_URL = "http://localhost:5001/pipeline/ejecutar"


@app.route("/api/pacientes/registrar", methods=["POST"])
def registrar_paciente():
    contexto = request.get_json(silent=True) or {}
    try:
        respuesta = requests.post(ORQUESTADOR_URL, json=contexto, timeout=10)
    except requests.RequestException as error:
        return jsonify({
            "mensaje": "No se pudo contactar el orquestador",
            "detalle": str(error)
        }), 502

    try:
        return jsonify(respuesta.json()), respuesta.status_code
    except ValueError:
        return jsonify({"mensaje": respuesta.text}), respuesta.status_code


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"estado": "ok", "servicio": "gateway"}), 200


if __name__ == "__main__":
    app.run(port=5000, debug=True)
