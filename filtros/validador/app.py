from flask import Flask, request, jsonify
import re

app = Flask(__name__)

CAMPOS_OBLIGATORIOS = ["cedula", "nombre", "apellido", "edad", "telefono", "email"]
REGEX_EMAIL = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


@app.route("/filtros/validar", methods=["POST"])
def validar():
    try:
        contexto = request.get_json(silent=True) or {}

        for campo in CAMPOS_OBLIGATORIOS:
            if contexto.get(campo) in (None, ""):
                return jsonify({
                    "mensaje": f"El campo '{campo}' es obligatorio",
                    "campo": campo
                }), 400

        cedula = str(contexto.get("cedula"))
        if not cedula.isdigit() or len(cedula) != 10:
            return jsonify({
                "mensaje": "La cédula debe tener 10 dígitos numéricos",
                "campo": "cedula"
            }), 400

        try:
            edad = int(contexto.get("edad"))
        except (TypeError, ValueError):
            return jsonify({
                "mensaje": "La edad debe ser un número entero",
                "campo": "edad"
            }), 400
        if edad < 0 or edad > 120:
            return jsonify({
                "mensaje": "La edad debe estar entre 0 y 120",
                "campo": "edad"
            }), 400

        telefono = str(contexto.get("telefono"))
        if not telefono.isdigit() or not (7 <= len(telefono) <= 15):
            return jsonify({
                "mensaje": "El teléfono debe tener entre 7 y 15 dígitos numéricos",
                "campo": "telefono"
            }), 400

        email = contexto.get("email")
        if not re.match(REGEX_EMAIL, email):
            return jsonify({
                "mensaje": "Ingrese un email válido",
                "campo": "email"
            }), 400

        return jsonify({
            "mensaje": "Datos validados correctamente",
            "datos_validados": True
        }), 200
    except Exception as error:
        return jsonify({"mensaje": str(error)}), 500


if __name__ == "__main__":
    app.run(port=5002, debug=True)
