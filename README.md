# 🗳️ Sistema de Consulta Electoral ONPE

**Aplicación web Flask para consultar datos de miembros de mesa electoral del Perú a través del portal de la ONPE** (Oficina Nacional de Procesos Electorales).

> ⚡ **Automatización de búsquedas individuales y masivas con extracción de datos en tiempo real**

---````md
## ⚡ Inicio Rápido (3 Pasos)

### **Paso 1: Crear y activar entorno virtual + instalar dependencias**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Mac
source venv/bin/activate

pip install -r requirements.txt
playwright install chromium
````

### **Paso 2: Ejecutar la aplicación**

```bash
python app.py
```

### **Paso 3: Abrir en navegador**

```
👉 http://localhost:5000
```

✅ **¡Ya está corriendo con entorno virtual!**

```
```


## 📱 Cómo usar la App (Rápido)

### **Consulta Individual**
1. Ve a la pestaña **"Consulta Individual"**
2. Ingresa un **DNI de 8 dígitos**
3. Haz clic en **"Consultar Datos"**
4. ✅ Obtienes los datos

### **Consulta Masiva (Excel)**
1. Ve a la pestaña **"Consulta Masiva"**
2. Sube un archivo Excel con columna **"DNI"**
3. Haz clic en **"Procesar Archivo"**
4. ✅ Tabla con todos los resultados

---

## ✨ Características

| Función | Descripción |
|---------|-------------|
| 🔍 **Consulta Individual** | Busca un DNI a la vez directamente en el portal ONPE |
| 📊 **Consulta Masiva (Excel)** | Carga múltiples DNIs desde archivo Excel/CSV |
| 🤖 **Automatización Completa** | Navegación automática usando Playwright + Chromium |
| 📝 **Extracción de Datos** | Obtiene: estado de miembro, región, provincia, distrito, local y dirección |
| 📋 **Tabla Interactiva** | Visualiza y descarga resultados en tiempo real |
| 🛡️ **Validaciones** | Verifica formato de DNI y archivos antes de procesar |

---

## 📋 Requisitos Previos

| Requisito | Versión |
|-----------|---------|
| Python | 3.11+ |
| Flask | Latest |
| Playwright | Latest |
| Pandas | Latest |
| Openpyxl | Latest |

---

## 🚀 Instalación

### Opción 1: Instalación Local

```bash
# 1. Clonar/acceder al proyecto
cd app-consulta-peru

# 2. (Opcional) Crear ambiente virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Descargar navegadores Playwright
playwright install chromium
```

### Opción 2: Con Docker

```bash
# Build con imagen optimizada
docker build -f Dockerfile.optimizado -t onpe-consulta:v1.2.0 .

# O con multistage (imagen más pequeña)
docker build -f Dockerfile.multistage -t onpe-consulta:v1.2.0-slim .

# Ejecutar contenedor
docker run -p 5000:5000 onpe-consulta:v1.2.0
```

---

## 📁 Estructura del Proyecto

```
app-consulta-peru/
│
├── app.py                          # 🎯 Aplicación Flask principal
├── scraper.py                      # 🔍 Lógica de web scraping ONPE
├── requirements.txt                # 📦 Dependencias Python
│
├── Dockerfile                      # 🐳 Imagen base
├── Dockerfile.multistage          # 🐳 Imagen optimizada con multistage
├── Dockerfile.optimizado          # 🐳 Imagen optimizada single-stage
├── .dockerignore                  # ⛔ Archivos excluidos de Docker
│
├── templates/
│   └── index.html                 # 💻 Interfaz web (HTML + JavaScript)
│
├── uploads/                       # 📤 Carpeta para archivos subidos
│
├── GUIA_RAPIDA.md                 # 📖 Guía de uso rápido
└── README.md                      # 📚 Este archivo
```

---

## 🔧 Uso

### Iniciar la Aplicación

```bash
python app.py
```

La aplicación estará disponible en: **http://localhost:5000**

### 📱 Interfaz Web

La aplicación tiene **2 pestañas principales**:

#### Tab 1: Consulta Individual
1. Ingresa un **DNI de 8 dígitos**
2. Haz clic en **"Consultar Datos"**
3. Visualiza los resultados en una tarjeta informativa

#### Tab 2: Consulta Masiva (Excel/CSV)
1. **Prepara tu archivo**:
   - Formato: `.xlsx`, `.xls` o `.csv`
   - Debe incluir una columna llamada **"DNI"**
   - Máximo 16 MB

2. **Cargua el archivo** usando el selector de archivos
3. Haz clic en **"Procesar Archivo"**
4. Los resultados se mostrarán en una tabla

---

## 📊 Formato de Archivos

### Excel/CSV Válido

```csv
DNI,Nombre,Cargo
12345678,Juan Pérez,Gerente
87654321,María López,Contador
11223344,Carlos García,Ingeniero
```

### Resultados Esperados

| DNI      | Miembro Mesa | Región | Provincia | Distrito | Local | Dirección |
|----------|---|---|---|---|---|---|
| 12345678 | SÍ | Lima | Lima | San Isidro | I.E. Peruana | Av. Casma 123 |
| 87654321 | NO | Callao | Callao | Callao | C.E. Miguel | Jr. Asia 456 |

---

## 🏗️ Arquitectura

### Endpoints de API

```
GET   /                           # Página principal
POST  /consulta                   # Consulta individual DNI
POST  /procesar-archivo          # Procesamiento masivo
```

### Flujo de Datos

```
Usuario
   ↓
[Navegador]
   ↓
Flask (app.py)
   ├─→ Valida entrada
   ├─→ Ejecuta scraper (scraper.py)
   │   └─→ Playwright + Chromium
   │       └─→ Portal ONPE
   │
   └─→ Retorna resultados (JSON/HTML)
```

---

## 🐳 Docker

### Tamaños de Imagen

| Dockerfile | Tamaño | Ventaja |
|-----------|---------|---------|
| `Dockerfile` | ~1.2 GB | Base, simple |
| `Dockerfile.optimizado` | ~1.2 GB | Single-stage, sin build tools |
| `Dockerfile.multistage` | ~1.1 GB | Más optimizado (descarta build tools) |

### Construir y Ejecutar

```bash
# Compilar imagen
docker build -f Dockerfile.optimizado -t mi-app:v1.2.0 .

# Ejecutar con volumen para uploads
docker run -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  mi-app:v1.2.0

# En Windows PowerShell
docker run -p 5000:5000 `
  -v ${PWD}/uploads:/app/uploads `
  mi-app:v1.2.0
```

### Health Check

```bash
# Ver estado del contenedor
docker ps --format "table {{.Names}}\t{{.Status}}"

# Verificar logs
docker logs <container_id>
```

---

## ⚙️ Configuración

### Variables en `app.py`

```python
app.config['UPLOAD_FOLDER'] = 'uploads'        # Carpeta de descargas
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Máximo 16MB por archivo
```

### Formatos Aceptados

✅ Excel: `.xlsx`, `.xls`  
✅ CSV: `.csv`  
❌ Otros: PDF, Word, Google Sheets, etc.

---

## 🚨 Validaciones

| Validación | Requisito |
|-----------|-----------|
| **DNI** | Exactamente 8 dígitos numéricos |
| **Archivos** | Máximo 16 MB |
| **Columna DNI** | Debe existir en el archivo |
| **DNIs Vacíos** | No se permiten |
| **Registros RENIEC** | El DNI debe estar registrado en RENIEC |

---

## 🐛 Troubleshooting

### Error: "playwright" no instalado
```bash
pip install playwright
playwright install chromium
```

### Error: "No se encontró columna DNI"
- Verifica que la columna se llama exactamente **"DNI"** (sin espacios)
- Revisa que sea la primera fila (header)

### Error: "DNI inválido"
- DNI debe tener **exactamente 8 dígitos**
- No debe contener letras o caracteres especiales
- Ejemplo válido: `12345678`

### Error: "Archivo muy grande"
- Máximo permitido: **16 MB**
- Divide archivos muy grandes en lotes

### Error: Docker build falla con Playwright
```bash
# Asegúrate de que .dockerignore no incluye .venv
cat .dockerignore

# Verifica que Dockerfile usa 'slim' no 'alpine'
# Alpine no es compatible con Playwright
```

---

## 🔗 Referencias

- [Portal ONPE Consulta Electoral](https://consultaelectoral.onpe.gob.pe/)
- [Documentación Flask](https://flask.palletsprojects.com/)
- [Documentación Playwright](https://playwright.dev/python/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)

---

## 📝 Requisitos del Sistema

```
CPU: 1+ cores
RAM: 512+ MB
Disk: 2+ GB (por imagen Docker)
Network: Conexión a internet (para ONPE)
```

---

## 👨‍💻 Desarrollo

### Añadir nuevas características

1. Crear rama: `git checkout -b feature/nueva-funcion`
2. Hacer cambios en `scraper.py` o `app.py`
3. Actualizar `requirements.txt` si añades dependencias
4. Probar localmente: `python app.py`
5. Commit y push

### Testing Local

```bash
# Prueba individual
python -c "from scraper import obtener_datos_onpe; print(obtener_datos_onpe('12345678'))"

# Prueba con app
curl -X POST http://localhost:5000/consulta -d "dni=12345678"
```

---

## ⚠️ Limitaciones

- ⏱️ **Velocidad limitada**: ONPE puede detectar automatización, añade delays
- 🔄 **Rate limiting**: Respecta tiempos entre consultas
- 🌐 **Dependencia externa**: Requiere acceso al portal ONPE
- 📱 **Playwright**: Necesita ~800 MB solo para Chromium

---

## 📄 Licencia

Este proyecto es de uso educativo.

---

## 📞 Contacto

**Autor**: betuel@ejemplo.com  
**Fecha**: 2024  
**Versión**: 1.2.0

### requirements.txt

```
flask                  # Framework web
playwright            # Automatización del navegador
openpyxl             # Lectura de archivos Excel
pandas               # Manejo de datos
```

### app.py - Configuración de uploads

```python
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB máximo
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv'}          # Formatos permitidos
```

## 🐛 Solución de Problemas

### Error: "ModuleNotFoundError: No module named 'openpyxl'"
```bash
pip install -r requirements.txt
```

### Error: "Playwright browsers not found"
```bash
playwright install
```

### Error: "Port 5000 already in use"
Cambia el puerto en la última línea de `app.py`:
```python
app.run(debug=True, port=5001)  # Usa el puerto 5001 en lugar de 5000
```

### Los datos no se extraen correctamente
- Verifica que el portal ONPE está disponible
- El tiempo de espera podría ser insuficiente (aumenta en `scraper.py`)
- Los selectores HTML pudieron haber cambiado

## 📝 Archivos Principales

### app.py
- `POST /consulta` - Consulta un DNI individual
- `POST /procesar-archivo` - Procesa archivo Excel con múltiples DNIs
- Maneja validations y errores

### scraper.py
- `obtener_datos_onpe(dni)` - Automatiza la consulta al portal ONPE
- Extrae datos de región, provincia, distrito, etc.
- Maneja excepciones y timeouts

### index.html
- Interfaz web responsive
- Dos pestañas: individual y masiva
- Tabla de resultados interactiva
- Estilos modernos con CSS Grid

## 📱 Características de la Interfaz

- ✅ Diseño responsive (móvil, tablet, desktop)
- ✅ Validación de DNI en tiempo real
- ✅ Tablas interactivas con scroll horizontal
- ✅ Indicadores visuales (badges de estado)
- ✅ Progreso de procesamiento
- ✅ Mensajes de error claros

## 🔒 Seguridad

- Validación de DNI (8 dígitos)
- Validación de tipo de archivo
- Límite de tamaño de archivo (16MB)
- Manejo seguro de archivos temporales

## 📞 Soporte

Si encuentras problemas:
1. Verifica que el portal ONPE esté disponible
2. Comprueba tu conexión a internet
3. Revisa los registros en la consola
4. Asegúrate de que las dependencias estén instaladas correctamente

## 📄 Licencia

Este proyecto es de uso interno.

---

**Última actualización**: Abril 2026
