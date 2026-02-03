from flask import Flask, render_template, request, jsonify, url_for, redirect
import db
from bson.objectid import ObjectId
import os 
from werkzeug.utils import secure_filename 
# 👇 AÑADIDO: Importar datetime para obtener el año actual
from datetime import datetime 

app = Flask(__name__)

# 👇 AÑADIDO: INYECTAR LA FUNCIÓN 'now' EN TODAS LAS PLANTILLAS
@app.context_processor
def inject_now():
    """Inyecta la función datetime.now() en el contexto de todas las plantillas."""
    return {'now': datetime.now}
# ------------------------------------------------------------------------

# --- CONFIGURACIÓN DE SUBIDA DE ARCHIVOS ---
# Definición de la carpeta relativa para guardar archivos subidos
UPLOAD_FOLDER_REL = 'static/img'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Construcción de la ruta absoluta para la carpeta de subida
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, UPLOAD_FOLDER_REL)

# Asegurarse de que la carpeta exista
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Función de ayuda para validar extensiones
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
# --- FIN CONFIGURACIÓN DE SUBIDA DE ARCHIVOS ---

# ==============================
#   FUNCIÓN DE GENERACIÓN DE RANGOS
# ==============================
def generate_odometer_list():
    """Genera la lista de valores máximos de kilometraje para el filtro."""
    
    km_list = []
    
    # 5,000 en 5,000 hasta 30,000
    km_list.extend(range(5000, 35000, 5000))
    
    # 10,000 en 10,000 hasta 100,000
    km_list.extend(range(40000, 110000, 10000))
        
    # 20,000 en 20,000 hasta 200,000
    km_list.extend(range(120000, 220000, 20000))
        
    # Fin de la secuencia improvisada
    km_list.append(250000)
    km_list.append(300000)
    km_list.append(500000) # Límite superior para el filtro
    
    # Nos aseguramos de que todos los valores sean únicos y estén ordenados
    return sorted(list(set(km_list)))


# ==============================
#   RUTA DE TEST PARA IMÁGENES
# ==============================
@app.route("/test_img")
def test_img():
    car = db.collection_vehicles.find_one()
    car_id_str = str(car["_id"]) 
    img = car.get("image_url", "")
    return f"""
    <h1>Test imagen</h1>
    <p>ID: {car_id_str}</p>
    <p>{img}</p>
    <img src="{img}" style="max-width:400px; border:2px solid black;">
    """

# ----------------------------------------------------
#       ✅ RUTA PRINCIPAL (HOME) - Solo landing page
# ----------------------------------------------------
@app.route("/", methods=["GET"])
def home():
    """Muestra la página de inicio/landing page con información de valor."""
    # HOME no lleva la clase de fondo de textura
    return render_template("home.html") 

# -----------------------------------------------------------------
#       ✅ NUEVA RUTA DE BÚSQUEDA (SEARCH) - Lógica de filtros
# -----------------------------------------------------------------
@app.route("/search", methods=["GET"])
def search():
    """Muestra el formulario de búsqueda avanzado y los resultados."""
    
    odometer_options = generate_odometer_list()
    manufacturers = db.get_all_manufacturers()
    provincias = db.get_all_provinces()
    
    # Agregamos body_class
    common_args = {
        "manufacturers": manufacturers,
        "provincias": provincias,
        "odometer_options": odometer_options,
        "body_class": "page-texture-bg" # ⬅️ APLICADO
    }
    
    if len(request.args) == 0:
        return render_template(
            "search.html", 
            show_results=False,
            **common_args
        )

    filters = request.args.to_dict()
    
    match_query = db.build_advanced_query(filters)
    results = db.search_advanced(match_query)
    stats = db.get_search_statistics(match_query)

    return render_template(
        "search.html", 
        show_results=True,
        results=results,
        search_stats=stats,
        **common_args
    )


# ==============================
#    RUTA DE DETALLES DEL COCHE
#    Endpoint: 'car_details'
# ==============================
@app.route("/car/<car_id>")
def car_details(car_id):
    car = db.get_car_by_id(car_id)
    if not car:
        return "Coche no encontrado", 404
    
    car['_id'] = str(car['_id']) 
    
    if not isinstance(car.get('equipamiento'), list):
        car['equipamiento'] = []
    
    # ⬅️ APLICADO
    return render_template("car_details.html", coche=car, body_class="page-texture-bg") 


# ==============================
#     RUTA PARA VENDER COCHE
# ==============================
@app.route("/add", methods=["GET", "POST"])
def add_car_page():
    if request.method == "GET":
        # ⬅️ APLICADO
        return render_template("add_car.html", manufacturers=db.get_all_manufacturers(), body_class="page-texture-bg")

    # --- Lógica de Manejo de Archivos ---
    image_url_to_save = ""
    if 'image_file' in request.files:
        file = request.files['image_file']
        
        if file.filename != '' and allowed_file(file.filename):
            
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            image_url_to_save = url_for('static', filename=f'img/{filename}')
            
            print(f"DEBUG: Imagen guardada en: {file_path}")
        else:
            print("DEBUG: Archivo no permitido o no seleccionado.")
            
    # --- FIN Lógica de Manejo de Archivos ---

    # 👇 CAMBIO CLAVE: Se añade el campo 'description'
    data = {
        "manufacturer": request.form.get("manufacturer").upper(),
        "model": request.form.get("model").upper(),
        "price": int(request.form.get("price")),
        "year": int(request.form.get("year")),
        "fuel": request.form.get("fuel").lower(),
        "transmission": request.form.get("transmission").lower(),
        "type": request.form.get("type").lower(),
        "odometer": int(request.form.get("odometer")),
        "provincia": request.form.get("provincia"),
        "tipo_venta": request.form.get("tipo_venta").upper(),
        "description": request.form.get("description", "").strip(), # ⬅️ NUEVO CAMPO
        "image_url": image_url_to_save
    }

    new_id = db.add_car(data)
    # ⬅️ APLICADO (Aunque sea una página de éxito, es interna)
    return render_template("add_success.html", car_id=str(new_id), body_class="page-texture-bg")


# ==============================
#  API: LISTA DE MODELOS POR MARCA
# ==============================
@app.route("/get_models")
def get_models():
    brand = request.args.get("manufacturer")
    
    print(f"DEBUG: Solicitud de modelos para la marca: {brand}") 
    
    models = db.get_models_by_brand(brand)
    
    print(f"DEBUG: Modelos encontrados: {len(models)}")
    
    return jsonify({"models": models})


# ==============================
#   SECCIONES ESTÁTICAS
# ==============================
@app.route("/about")
def about():
    # ⬅️ APLICADO
    return render_template("about.html", hero=False, active="about", body_class="page-texture-bg")


@app.route("/contact")
def contact():
    car_id_from_url = request.args.get('car_id')
    car_info = None
    
    if car_id_from_url:
        found_car = db.get_car_by_id(car_id_from_url)
        
        if found_car:
            car_info = {
                'id': str(found_car.get('_id')),
                'nombre': f"{found_car.get('manufacturer')} {found_car.get('model')}"
            }
            
    # ⬅️ APLICADO
    return render_template("contact.html", 
                           hero=False, 
                           active="contact",
                           car_info=car_info,
                           body_class="page-texture-bg" 
                          )


# ==============================
#     INICIO DEL SERVIDOR
# ==============================
if __name__ == "__main__":
    app.run(debug=True, port=8000)