import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from flask import Flask, request, jsonify
from db.db import obtener_conexion

app = Flask(__name__)


@app.route("/filtros/registrar", methods=["POST"])
def registrar():
    contexto = request.get_json(silent=True) or {}
    cedula = contexto.get("cedula")
    nombre = contexto.get("nombre")
    apellido = contexto.get("apellido")
    edad = contexto.get("edad")
    telefono = contexto.get("telefono")
    email = contexto.get("email")

    conn = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM pacientes WHERE cedula = %s", (cedula,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return jsonify({
                "mensaje": f"Ya existe un paciente con la cédula {cedula}"
            }), 409

        cursor.execute(
            """INSERT INTO pacientes (cedula, nombre, apellido, edad, telefono, email)
               VALUES (%s, %s, %s, %s, %s, %s)
               RETURNING id, fecha_registro""",
            (cedula, nombre, apellido, edad, telefono, email)
        )
        paciente = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({
            "mensaje": "Paciente registrado exitosamente",
            "id": paciente["id"],
            "fecha_registro": paciente["fecha_registro"].isoformat()
        }), 201

    except Exception as error:
        if conn is not None:
            conn.rollback()
            conn.close()
        return jsonify({"mensaje": str(error)}), 500


@app.route("/pacientes", methods=["GET"])
def listar_pacientes():
    try:
        conn = obtener_conexion()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pacientes ORDER BY id")
        pacientes = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({
            "mensaje": "Lista de pacientes",
            "datos": pacientes
        }), 200
    except Exception as error:
        return jsonify({"mensaje": str(error)}), 500


if __name__ == "__main__":
    app.run(port=5003, debug=True)
