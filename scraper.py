from playwright.sync_api import sync_playwright
import time

def obtener_datos_onpe(dni):
    """
    Obtiene datos del portal ONPE para un DNI específico.
    
    Características:
    - Anti-detección de automatización
    - Manejo de reCAPTCHA
    - Mejor manejo de JavaScript y redirecciones
    - Debug detallado
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                '--disable-dev-shm-usage',
                '--disable-gpu',
            ]
        )
        
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        # Script anti-detección para evitar que detecten que es Playwright
        context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false,
            });
            window.chrome = {
                runtime: {},
            };
        """)
        
        page = context.new_page()

        try:
            print(f"\n{'='*70}")
            print(f"[+] INICIANDO CONSULTA PARA DNI: {dni}")
            print(f"{'='*70}")

            # Paso 1: Acceder a la página
            print(f"[1] Accediendo a https://consultaelectoral.onpe.gob.pe/inicio...")
            page.goto("https://consultaelectoral.onpe.gob.pe/inicio", timeout=60000, wait_until="networkidle")
            
            print(f"[✓] Página cargada. URL: {page.url}")
            time.sleep(2)

            # Paso 2: Debug inicial
            print(f"[2] Analizando estructura de la página...")
            
            try:
                body_text = page.locator("body").inner_text()
                print(f"[DEBUG] Texto visible (primeros 300 chars): {body_text[:300]}")
            except Exception as e:
                print(f"[ERROR] No se pudo obtener texto: {e}")

            # Paso 3: Buscar todos los inputs
            print(f"[3] Buscando campos input...")
            
            inputs = page.locator("input").all()
            print(f"[DEBUG] Total de inputs encontrados: {len(inputs)}")
            
            for idx, inp in enumerate(inputs):
                try:
                    inp_type = inp.get_attribute("type") or "text"
                    inp_name = inp.get_attribute("name") or ""
                    inp_id = inp.get_attribute("id") or ""
                    inp_placeholder = inp.get_attribute("placeholder") or ""
                    inp_visible = inp.is_visible()
                    
                    attrs = f"type={inp_type}, name={inp_name}, id={inp_id}, placeholder={inp_placeholder}"
                    print(f"  Input[{idx}]: {attrs} | visible={inp_visible}")
                except Exception as e:
                    print(f"  Input[{idx}]: Error al obtener atributos - {e}")

            # Paso 4: Encontrar y rellenar el campo DNI
            print(f"[4] Buscando y rellenando campo DNI...")
            
            dni_input = None
            
            # Estrategia 1: Por placeholder
            try:
                candidates = page.locator("input[placeholder*='DNI']").all()
                if candidates:
                    dni_input = candidates[0]
                    print(f"  ✓ Encontrado por placeholder")
            except:
                pass
            
            # Estrategia 2: Por name
            if not dni_input:
                try:
                    candidates = page.locator("input[name='dni']").all()
                    if candidates:
                        dni_input = candidates[0]
                        print(f"  ✓ Encontrado por name")
                except:
                    pass
            
            # Estrategia 3: Por tipo text (el más probable)
            if not dni_input:
                try:
                    candidates = page.locator("input[type='text']").all()
                    if candidates:
                        dni_input = candidates[0]
                        print(f"  ✓ Usando primer input[type='text']")
                except:
                    pass
            
            # Estrategia 4: Cualquier input
            if not dni_input:
                if inputs:
                    dni_input = inputs[0]
                    print(f"  ✓ Usando primer input encontrado")
            
            if not dni_input:
                raise Exception(f"❌ No se encontró ningún campo input (se encontraron {len(inputs)} inputs)")

            # Rellenar el campo
            print(f"[5] Rellenando campo con DNI: {dni}")
            dni_input.scroll_into_view_if_needed()
            time.sleep(0.3)
            dni_input.fill(dni)
            time.sleep(0.5)
            
            # Verificar
            try:
                valor = dni_input.input_value()
                print(f"  ✓ Campo rellenado. Valor: {valor}")
            except:
                print(f"  ⚠ No se pudo verificar el valor")

            # Paso 5: Buscar y hacer clic en botón
            print(f"[6] Buscando botón de consulta...")
            
            buttons = page.locator("button").all()
            print(f"[DEBUG] Total de botones encontrados: {len(buttons)}")
            
            for idx, btn in enumerate(buttons):
                try:
                    text = btn.text_content() or ""
                    visible = btn.is_visible()
                    print(f"  Button[{idx}]: '{text.strip()[:50]}' | visible={visible}")
                except:
                    pass

            button = None
            
            # Buscar por texto
            for btn in buttons:
                try:
                    text = btn.text_content() or ""
                    if "CONSULTAR" in text.upper() or "BUSCAR" in text.upper():
                        button = btn
                        print(f"  ✓ Botón encontrado: '{text.strip()}'")
                        break
                except:
                    pass
            
            # Si no encontramos, usar el primer botón visible
            if not button:
                for btn in buttons:
                    if btn.is_visible():
                        button = btn
                        print(f"  ⚠ Usando primer botón visible")
                        break
            
            # Si aún no hay botón, usar el primero
            if not button:
                if buttons:
                    button = buttons[0]
                    print(f"  ⚠ Usando primer botón")

            if not button:
                raise Exception("❌ No se encontró boton para hacer clic")

            # Hacer clic
            print(f"[7] Haciendo clic en botón...")
            button.scroll_into_view_if_needed()
            time.sleep(0.3)
            button.click()
            
            # ESPERAR REDIRECCIÓN Y RECAPTCHA
            print(f"[8] Esperando redirección (puede incluir reCAPTCHA)...")
            print(f"    IMPORTANTE: Si hay reCAPTCHA, resuélvelo manualmente en 60 segundos...")
            
            try:
                page.wait_for_load_state("networkidle", timeout=60000)
            except:
                print(f"  ⚠ Timeout en networkidle, continuando...")
                time.sleep(5)
            
            time.sleep(3)
            
            nueva_url = page.url
            print(f"  ✓ URL actual: {nueva_url}")

            # Paso 6: Extraer datos
            print(f"[9] Extrayendo datos de la página...")
            
            texto = page.locator("body").inner_text()
            lineas = [l.strip() for l in texto.split("\n") if l.strip()]
            
            print(f"[DEBUG] Total de líneas: {len(lineas)}")
            print(f"\n[DEBUG] Primeras 60 líneas:")
            for i in range(min(60, len(lineas))):
                print(f"  {i:2d}: {lineas[i][:120]}")

            # Parsear resultados
            texto_upper = texto.upper()
            
            # Lógica: buscar la ETIQUETA EXACTA como línea completa
            # Cuando SÍ eres: "ERES MIEMBRO DE MESA"
            # Cuando NO eres: "NO ERES MIEMBRO DE MESA"
            # Igual para suplentes
            
            def obtener_estado(lineas, etiqueta_si, etiqueta_no):
                """Busca ambas variantes exactas de la etiqueta"""
                for linea in lineas:
                    linea_limpia = linea.upper().strip()
                    if linea_limpia == etiqueta_si:
                        return "SÍ"
                    elif linea_limpia == etiqueta_no:
                        return "NO"
                return "NO"  # Default NO
            
            es_miembro_mesa = obtener_estado(lineas, "ERES MIEMBRO DE MESA", "NO ERES MIEMBRO DE MESA")
            es_primer_suplente = obtener_estado(lineas, "ERES PRIMER SUPLENTE", "NO ERES PRIMER SUPLENTE")
            es_segundo_suplente = obtener_estado(lineas, "ERES SEGUNDO SUPLENTE", "NO ERES SEGUNDO SUPLENTE")
            
            print(f"\n[DEBUG] Etiquetas encontradas:")
            print(f"[DEBUG]   Miembro de Mesa: {es_miembro_mesa}")
            print(f"[DEBUG]   Primer Suplente: {es_primer_suplente}")
            print(f"[DEBUG]   Segundo Suplente: {es_segundo_suplente}\n")
            
            data = {
                "dni": dni,
                "status": "success",
                "es_miembro_mesa": es_miembro_mesa,
                "es_primer_suplente": es_primer_suplente,
                "es_segundo_suplente": es_segundo_suplente
            }

            print(f"\n[10] Extrayendo información...")
            print(f"     Miembro de Mesa: {data['es_miembro_mesa']}")
            print(f"     Primer Suplente: {data['es_primer_suplente']}")
            print(f"     Segundo Suplente: {data['es_segundo_suplente']}")

            # Extrac datos
            for i in range(len(lineas)):
                linea = lineas[i]
                linea_upper = linea.upper()
                
                if "NOMBRES Y APELL" in linea_upper and i + 1 < len(lineas):
                    data["nombres"] = lineas[i + 1]
                    print(f"     Nombres: {lineas[i + 1][:50]}")
                
                if "REGIÓN" in linea_upper and i + 1 < len(lineas):
                    data["region"] = lineas[i + 1]
                    print(f"     Región: {lineas[i + 1]}")

                if "PROVINCIA" in linea_upper and i + 1 < len(lineas):
                    data["provincia"] = lineas[i + 1]
                    print(f"     Provincia: {lineas[i + 1]}")

                if "DISTRITO" in linea_upper and i + 1 < len(lineas):
                    data["distrito"] = lineas[i + 1]
                    print(f"     Distrito: {lineas[i + 1]}")

                if "LOCAL DE VOTACIÓN" in linea_upper and i + 1 < len(lineas):
                    j = i + 1
                    while j < len(lineas) and lineas[j].upper() in ["VER", "MAPA"]:
                        j += 1
                    if j < len(lineas):
                        data["local_votacion"] = lineas[j]
                        print(f"     Local: {lineas[j][:50]}")

                if any(x in linea_upper for x in ["JR ", "AV ", "CALLE", "JIRÓN", "AVENIDA"]):
                    if "direccion" not in data:
                        data["direccion"] = linea
                        print(f"     Dirección: {linea[:50]}")

                if "N° DE MESA" in linea_upper and i + 1 < len(lineas):
                    data["mesa"] = lineas[i + 1]
                    print(f"     Mesa: {lineas[i + 1]}")

                if "N° DE ORDEN" in linea_upper and i + 1 < len(lineas):
                    data["orden"] = lineas[i + 1]
                    print(f"     Orden: {lineas[i + 1]}")

                if "PABELLÓN" in linea_upper and i + 1 < len(lineas):
                    data["pabellon"] = lineas[i + 1]
                    print(f"     Pabellón: {lineas[i + 1]}")

                if linea_upper in ["PISO", "PISO:"] and i + 1 < len(lineas):
                    data["piso"] = lineas[i + 1]
                    print(f"     Piso: {lineas[i + 1]}")

                if linea_upper in ["AULA", "AULA:"] and i + 1 < len(lineas):
                    data["aula"] = lineas[i + 1]
                    print(f"     Aula: {lineas[i + 1]}")

            # Defaults
            for key in ["nombres", "region", "provincia", "distrito", "local_votacion", "direccion", "mesa", "orden", "pabellon", "piso", "aula"]:
                data.setdefault(key, "No disponible")

            print(f"\n{'='*70}")
            print(f"[✓] CONSULTA COMPLETADA EXITOSAMENTE")
            print(f"{'='*70}\n")
            
            return data

        except Exception as e:
            print(f"\n{'='*70}")
            print(f"[✗] ERROR DURANTE LA CONSULTA")
            print(f"{'='*70}")
            print(f"Error: {str(e)}\n")
            import traceback
            traceback.print_exc()
            
            return {
                "status": "error",
                "dni": dni,
                "message": f"Error al consultar ONPE: {str(e)}"
            }

        finally:
            try:
                context.close()
                browser.close()
            except:
                pass