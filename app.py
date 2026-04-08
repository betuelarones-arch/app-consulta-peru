from flask import Flask, render_template, request, jsonify, session, send_file
from scraper import obtener_datos_onpe
import pandas as pd
import os
from werkzeug.utils import secure_filename
from io import BytesIO
import secrets

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB máximo
app.secret_key = secrets.token_hex(16)  # Clave secreta para sesiones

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
                    "nombres": "-",
                    "es_miembro_mesa": "ERROR",
                    "es_primer_suplente": "-",
                    "es_segundo_suplente": "-",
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
                    "nombres": "-",
                    "es_miembro_mesa": "ERROR",
                    "es_primer_suplente": "-",
                    "es_segundo_suplente": "-",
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
                    "nombres": resultado.get("nombres", "-"),
                    "es_miembro_mesa": resultado.get("es_miembro_mesa", "-"),
                    "es_primer_suplente": resultado.get("es_primer_suplente", "-"),
                    "es_segundo_suplente": resultado.get("es_segundo_suplente", "-"),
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

        # Guardar resultados en la sesión
        session['ultimos_resultados'] = resultados
        session['nombre_archivo'] = filename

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




@app.route('/descargar-csv', methods=['GET'])
def descargar_csv():
    """Endpoint para descargar los resultados en formato CSV"""
    try:
        resultados = session.get('ultimos_resultados')
        
        if not resultados:
            return jsonify({"status": "error", "message": "No hay datos para descargar"}), 400

        df = pd.DataFrame(resultados)
        
        # Mapeo de columnas con etiquetas legibles
        columnas_etiquetas = {
            'dni': 'DNI',
            'nombres': 'Nombres y Apellidos',
            'es_miembro_mesa': 'Miembro de Mesa',
            'es_primer_suplente': 'Primer Suplente',
            'es_segundo_suplente': 'Segundo Suplente',
            'region': 'Región',
            'provincia': 'Provincia',
            'distrito': 'Distrito',
            'local_votacion': 'Local de Votación',
            'direccion': 'Dirección',
            'mesa': 'Nº Mesa',
            'orden': 'Nº Orden',
            'pabellon': 'Pabellón',
            'piso': 'Piso',
            'aula': 'Aula',
            'error': 'Error'
        }
        
        columnas_orden = [c for c in columnas_etiquetas.keys() if c in df.columns]
        df = df[columnas_orden]
        df = df.rename(columns=columnas_etiquetas)
        df = df.fillna('')
        
        # Escribir CSV correctamente
        output = BytesIO()
        df.to_csv(output, index=False, encoding='utf-8-sig', sep=',')
        output.seek(0)
        
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return send_file(
            output,
            mimetype='text/csv; charset=utf-8',
            as_attachment=True,
            download_name=f'consulta_electoral_{timestamp}.csv'
        )
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error: {str(e)}"}), 500

@app.route('/descargar-excel', methods=['GET'])
def descargar_excel():
    """Endpoint para descargar los resultados en formato Excel"""
    try:
        resultados = session.get('ultimos_resultados')
        
        if not resultados:
            return jsonify({"status": "error", "message": "No hay datos para descargar"}), 400

        df = pd.DataFrame(resultados)
        
        # Mapeo de columnas
        columnas_etiquetas = {
            'dni': 'DNI',
            'nombres': 'Nombres y Apellidos',
            'es_miembro_mesa': 'Miembro de Mesa',
            'es_primer_suplente': 'Primer Suplente',
            'es_segundo_suplente': 'Segundo Suplente',
            'region': 'Región',
            'provincia': 'Provincia',
            'distrito': 'Distrito',
            'local_votacion': 'Local de Votación',
            'direccion': 'Dirección',
            'mesa': 'Nº Mesa',
            'orden': 'Nº Orden',
            'pabellon': 'Pabellón',
            'piso': 'Piso',
            'aula': 'Aula',
            'error': 'Error'
        }
        
        columnas_orden = [c for c in columnas_etiquetas.keys() if c in df.columns]
        df = df[columnas_orden]
        df = df.rename(columns=columnas_etiquetas)
        df = df.fillna('')
        
        # Crear buffer
        output = BytesIO()
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Resultados', index=False)
            
            workbook = writer.book
            worksheet = writer.sheets['Resultados']
            
            # Importar estilos
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter
            
            # Estilo para encabezado
            header_fill = PatternFill(start_color='1a3a52', end_color='1a3a52', fill_type='solid')
            header_font = Font(bold=True, color='FFFFFF', size=12)
            header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=False)
            
            # Estilo para datos
            data_alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # Aplicar estilos a encabezado
            for col_num, column_title in enumerate(df.columns, 1):
                cell = worksheet.cell(row=1, column=col_num)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = header_alignment
                cell.border = thin_border
            
            # Aplicar estilos a datos y ajustar ancho
            for col_num, column_title in enumerate(df.columns, 1):
                col_letter = get_column_letter(col_num)
                
                # Calcular ancho óptimo
                max_length = len(str(column_title)) + 2
                for cell in worksheet[col_letter]:
                    if cell.row > 1:
                        cell_length = len(str(cell.value)) if cell.value else 0
                        if cell_length > max_length:
                            max_length = cell_length
                
                worksheet.column_dimensions[col_letter].width = min(max_length + 2, 50)
                
                # Aplicar formato a celdas de datos
                for row_num in range(2, worksheet.max_row + 1):
                    cell = worksheet.cell(row=row_num, column=col_num)
                    cell.alignment = data_alignment
                    cell.border = thin_border
            
            # Filas alternas con fondo claro
            light_fill = PatternFill(start_color='f5f5f5', end_color='f5f5f5', fill_type='solid')
            for row_num in range(2, worksheet.max_row + 1):
                if row_num % 2 == 0:
                    for col_num in range(1, len(df.columns) + 1):
                        worksheet.cell(row=row_num, column=col_num).fill = light_fill
            
            # Congelar encabezado
            worksheet.freeze_panes = 'A2'
        
        output.seek(0)
        
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'consulta_electoral_{timestamp}.xlsx'
        )
    
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)