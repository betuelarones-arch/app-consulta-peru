from flask import Flask, render_template, request, jsonify
from scraper import obtener_datos_onpe
import pandas as pd
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB máximo

# Crear carpeta de uploads si no existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/consulta', methods=['POST'])
def consulta():
    """Endpoint para consultar un DNI individual"""
    dni = request.form.get('dni', '').strip()

    if not dni.isdigit() or len(dni) != 8:
        return render_template('index.html', error="DNI inválido")

    resultado = obtener_datos_onpe(dni)

    if resultado["status"] == "error":
        return render_template('index.html', error=resultado["message"])

    return render_template('index.html', data=resultado)


@app.route('/procesar-archivo', methods=['POST'])
def procesar_archivo():
    """Endpoint para procesar archivo Excel con múltiples DNIs"""
    try:
        # Validar que se envió un archivo
        if 'archivo' not in request.files:
            return jsonify({"status": "error", "message": "No se envió archivo"}), 400

        file = request.files['archivo']

        if file.filename == '':
            return jsonify({"status": "error", "message": "Archivo sin nombre"}), 400

        if not allowed_file(file.filename):
            return jsonify({
                "status": "error",
                "message": "Formato no permitido. Use: xlsx, xls o csv"
            }), 400

        # Guardar archivo temporalmente
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Leer archivo
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(filepath)
            else:
                df = pd.read_excel(filepath)
        except Exception as e:
            os.remove(filepath)
            return jsonify({
                "status": "error",
                "message": f"Error al leer archivo: {str(e)}"
            }), 400

        # Validar que existe columna DNI
        columna_dni = None
        for col in df.columns:
            if 'dni' in col.lower():
                columna_dni = col
                break

        if not columna_dni:
            os.remove(filepath)
            return jsonify({
                "status": "error",
                "message": "No se encontró columna 'DNI' en el archivo"
            }), 400

        # Procesar cada DNI
        resultados = []
        total = len(df)

        for idx, row in df.iterrows():
            dni = str(row[columna_dni]).strip()

            # Validar DNI
            if not dni.isdigit() or len(dni) != 8:
                resultados.append({
                    "dni": dni,
                    "es_miembro_mesa": "ERROR",
                    "nombres": "-",
                    "region": "-",
                    "provincia": "-",
                    "distrito": "-",
                    "local_votacion": "-",
                    "direccion": "-",
                    "mesa": "-",
                    "orden": "-",
                    "pabellon": "-",
                    "piso": "-",
                    "aula": "-",
                    "error": "DNI inválido"
                })
                continue

            # Consultar ONPE
            print(f"[{idx + 1}/{total}] Procesando DNI: {dni}")
            resultado = obtener_datos_onpe(dni)

            if resultado["status"] == "error":
                resultados.append({
                    "dni": dni,
                    "es_miembro_mesa": "ERROR",
                    "nombres": "-",
                    "region": "-",
                    "provincia": "-",
                    "distrito": "-",
                    "local_votacion": "-",
                    "direccion": "-",
                    "mesa": "-",
                    "orden": "-",
                    "pabellon": "-",
                    "piso": "-",
                    "aula": "-",
                    "error": resultado.get("message", "Error desconocido")
                })
            else:
                resultados.append({
                    "dni": resultado.get("dni", dni),
                    "es_miembro_mesa": resultado.get("es_miembro_mesa", "-"),
                    "nombres": resultado.get("nombres", "-"),
                    "region": resultado.get("region", "-"),
                    "provincia": resultado.get("provincia", "-"),
                    "distrito": resultado.get("distrito", "-"),
                    "local_votacion": resultado.get("local_votacion", "-"),
                    "direccion": resultado.get("direccion", "-"),
                    "mesa": resultado.get("mesa", "-"),
                    "orden": resultado.get("orden", "-"),
                    "pabellon": resultado.get("pabellon", "-"),
                    "piso": resultado.get("piso", "-"),
                    "aula": resultado.get("aula", "-"),
                })

        # Eliminar archivo temporal
        os.remove(filepath)

        return jsonify({
            "status": "success",
            "message": f"Se procesaron {total} registros",
            "resultados": resultados
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error inesperado: {str(e)}"
        }), 500


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)