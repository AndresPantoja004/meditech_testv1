from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

TUBERIA = [
    {
        "nombre": "Validador",
        "url": "http://localhost:5002/filtros/validar"
    },
    {
        "nombre": "Registrador",
        "url": "http://localhost:5003/filtros/registrar"
    }
]


@app.route("/pipeline/ejecutar", methods=["POST"])
def ejecutar():
    contexto = request.get_json(silent=True) or {}
    historial = []

    for paso in TUBERIA:
        try:
            respuesta = requests.post(paso["url"], json=contexto, timeout=5)
        except requests.RequestException as error:
            historial.append({
                "paso": paso["nombre"],
                "status": 502,
                "error": str(error)
            })
            return jsonify({
                "mensaje": f"No se pudo contactar el filtro {paso['nombre']}",
                "historial": historial
            }), 502

        try:
            datos = respuesta.json()
        except ValueError:
            datos = {"mensaje": respuesta.text}

        historial.append({
            "paso": paso["nombre"],
            "status": respuesta.status_code,
            "respuesta": datos
        })

        if respuesta.status_code >= 400:
            return jsonify({
                "mensaje": f"El pipeline falló en el paso: {paso['nombre']}",
                "detalle": datos,
                "historial": historial
            }), respuesta.status_code

        if isinstance(datos, dict):
            for clave, valor in datos.items():
                if clave != "mensaje":
                    contexto[clave] = valor

    return jsonify({
        "mensaje": "Pipeline ejecutado exitosamente",
        "resultado": historial[-1]["respuesta"] if historial else {},
        "historial": historial
    }), 201


if __name__ == "__main__":
    app.run(port=5001, debug=True)
