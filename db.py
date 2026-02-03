import os
import sys
import pymongo # Asegúrate de que importas pymongo
import dotenv
from bson import ObjectId

dotenv.load_dotenv()
strconectDB = os.getenv("strconectDB")

try:
    client = pymongo.MongoClient(strconectDB) 
    print("✅ Conectado correctamente a MongoDB Atlas")
except Exception as e:
    print("❌ Error en la conexión con MongoDB:", e)
    sys.exit(1)

db = client.cars_db
collection_vehicles = db["vehicles"]

# ============================
# ✅ OPTIMIZACIÓN CRÍTICA: CREACIÓN DE ÍNDICES
# ============================
def create_indexes():
    """Crea índices clave para optimizar las consultas de búsqueda y ordenación."""
    
    # Índice para la ordenación por precio (la más crítica para tu lentitud)
    if collection_vehicles.index_information().get('price_1') is None:
        collection_vehicles.create_index([("price", pymongo.ASCENDING)], name='price_1')
        print("✅ Índice 'price_1' creado para búsquedas rápidas.")
        
    # Índice compuesto para los filtros principales (Marca y Modelo)
    if collection_vehicles.index_information().get('manufacturer_model_1') is None:
        collection_vehicles.create_index([
            ("manufacturer", pymongo.ASCENDING), 
            ("model", pymongo.ASCENDING)
        ], name='manufacturer_model_1')
        print("✅ Índice 'manufacturer_model_1' creado para filtros por marca/modelo.")

# ⚠️ EJECUTA LA CREACIÓN DE ÍNDICES UNA VEZ
create_indexes()


# ===========================================
#   ✨ MODELOS / MARCAS PARA SELECT DINÁMICO
# ===========================================
def get_models_by_brand(brand: str):
    """
    Devuelve todos los modelos disponibles para una marca.
    """
    # FIX 1: Convertir la marca a MAYÚSCULAS (ya estaba, es correcto)
    brand_upper = brand.upper() 
    
    # Se usa 'set' para asegurar que solo hay valores únicos
    # Solo proyectamos el campo "model" para optimizar la consulta
    cursor = collection_vehicles.find({"manufacturer": brand_upper}, {"model": 1})

    # FIX 2: Mapeamos los modelos a STRINGS y filtramos los valores nulos (None)
    modelos_unicos = set()
    for doc in cursor:
        model = doc.get("model")
        if model is not None:
            # ✅ Convertimos a string explícitamente para evitar el TypeError al ordenar
            modelos_unicos.add(str(model))

    # Ordenamos y devolvemos la lista
    return sorted(list(modelos_unicos))
def get_all_manufacturers():
    """
    Devuelve todas las marcas disponibles en la colección.
    """
    cursor = collection_vehicles.distinct("manufacturer")
    return sorted(cursor)


def get_all_provinces():
    """
    Devuelve todas las provincias disponibles.
    """
    cursor = collection_vehicles.distinct("provincia")
    return sorted(cursor)


# ============================
#       CRUD COMPLETO
# ============================
def add_car(data: dict):
    result = collection_vehicles.insert_one(data)
    return result.inserted_id


def get_car_by_id(car_id: str):
    try:
        oid = ObjectId(car_id)
    except Exception:
        return None
    return collection_vehicles.find_one({"_id": oid})


def update_car(car_id: str, new_data: dict):
    try:
        oid = ObjectId(car_id)
    except Exception:
        return 0
    result = collection_vehicles.update_one({"_id": oid}, {"$set": new_data})
    return result.modified_count


def delete_car(car_id: str):
    try:
        oid = ObjectId(car_id)
    except Exception:
        return 0
    result = collection_vehicles.delete_one({"_id": oid})
    return result.deleted_count


# ============================================
#      🔍 CONSTRUCCIÓN DE LA QUERY
# ============================================
def build_advanced_query(filters: dict):
    """
    Recibe un diccionario con los filtros GET y construye el objeto de consulta MongoDB ($match).
    """

    query = {}

    # CAMPOS DIRECTOS (texto)
    if "manufacturer" in filters and filters["manufacturer"]:
        query["manufacturer"] = filters["manufacturer"]

    if "model" in filters and filters["model"]:
        query["model"] = filters["model"]
        
    # ... (resto de filtros) ...

    if "provincia" in filters and filters["provincia"]:
        query["provincia"] = filters["provincia"]

    if "tipo_venta" in filters and filters["tipo_venta"]:
        query["tipo_venta"] = filters["tipo_venta"]

    if "fuel" in filters and filters["fuel"]:
        query["fuel"] = filters["fuel"]

    if "transmission" in filters and filters["transmission"]:
        query["transmission"] = filters["transmission"]

    if "type" in filters and filters["type"]:
        query["type"] = filters["type"]

    # RANGOS NUMÉRICOS
    if "price_max" in filters and filters["price_max"]:
        try:
            query["price"] = {"$lte": int(filters["price_max"])}
        except ValueError:
            pass

    if "km_max" in filters and filters["km_max"]:
        try:
            query["odometer"] = {"$lte": int(filters["km_max"])}
        except ValueError:
            pass

    if "year_min" in filters and filters["year_min"]:
        try:
            query["year"] = {"$gte": int(filters["year_min"])}
        except ValueError:
            pass

    return query


# ============================================
#      🔍 BÚSQUEDA AVANZADA (EJECUCIÓN CON DEDUPLICACIÓN)
# ============================================
def search_advanced(match_query: dict):
    
    print("🔍 QUERY GENERADA (Búsqueda):", match_query)

    # 1. Ejecutar la búsqueda y obtener los resultados brutos (incluyendo duplicados)
    cursor = collection_vehicles.find(match_query).sort("price", 1).limit(500) 
    raw_results = list(cursor)
    
    # 2. Deduplicación de resultados
    unique_listings = {}
    
    for car in raw_results:
        # Creamos una clave única con los campos más importantes. 
        # Si dos coches tienen los mismos valores en estos campos, son considerados duplicados.
        unique_key = (
            car.get("manufacturer"),
            car.get("model"),
            car.get("price"),
            car.get("year"),
            car.get("odometer"),
            car.get("provincia")
        )
        
        # Guardamos el coche solo si la clave no ha sido vista antes.
        # Esto asegura que si hay 9 entradas idénticas, solo se guarde la primera.
        if unique_key not in unique_listings:
            unique_listings[unique_key] = car

    # 3. Devolvemos la lista de resultados únicos (limitando a 120 por si el raw results fue más grande)
    deduplicated_results = list(unique_listings.values())
    
    print(f"DEBUG: Resultados crudos: {len(raw_results)}, Resultados únicos: {len(deduplicated_results)}")

    return deduplicated_results[:120] # Limitamos a los primeros 120 únicos (si hay tantos)


# ============================================
#   ✨ FRAMEWORK DE AGREGACIÓN COMPLEJO (MAI)
# ============================================
def get_search_statistics(match_query: dict):
    
    print("📊 QUERY GENERADA (Agregación):", match_query)

    pipeline = [
        {"$match": match_query},
        {"$group": {
            "_id": None, 
            "count": {"$sum": 1},
            "avg_price": {"$avg": "$price"},
            "max_price": {"$max": "$price"},
            "min_price": {"$min": "$price"},
            "avg_year": {"$avg": "$year"},
            "avg_odometer": {"$avg": "$odometer"},
        }},
        {"$project": {
            "_id": 0,
            "count": "$count",
            "avg_price": {"$round": ["$avg_price", 0]}, 
            "max_price": 1,
            "min_price": 1,
            "avg_year": {"$round": ["$avg_year", 0]},
            "avg_odometer": {"$round": ["$avg_odometer", 0]},
        }}
    ]

    try:
        stats = list(collection_vehicles.aggregate(pipeline))
        return stats[0] if stats and stats[0].get("count", 0) > 0 else None
    except Exception as e:
        print("❌ Error en agregación:", e)
        return None