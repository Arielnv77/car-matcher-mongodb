"""
Script de limpieza y normalización de datos de vehículos
Autor: Mejorado con todas las funcionalidades avanzadas
"""

import pandas as pd
import numpy as np
import re
from pathlib import Path
import logging
import random

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class VehicleDataCleaner:
    """Clase para limpiar y normalizar datos de vehículos"""
    
    REQUIRED_COLS = [
        "id", "price", "year", "manufacturer", "model", "condition",
        "cylinders", "fuel", "odometer", "title_status", "transmission",
        "drive", "size", "type", "state", "region", "posting_date", "image_url"
    ]
    
    PRICE_MIN = 500
    PRICE_MAX = 150000
    YEAR_MIN = 1985
    YEAR_MAX = 2024
    ODOMETER_MAX = 500000

    # Provincias españolas
    PROVINCIAS = [
        "Madrid", "Barcelona", "Valencia", "Sevilla", "MÁLAGA", "Zaragoza",
        "A Coruña", "Murcia", "Valladolid", "Toledo", "Bilbao",
        "Santander", "Oviedo", "Palma", "Las Palmas", "Tenerife"
    ]

    # Traducción de condición
    CONDITION_MAPPING = {
        "excellent": "EXCELENTE",
        "good": "BUENA",
        "fair": "NORMAL",
        "salvage": "SINIESTRADO",
        "new": "NUEVO",
        "like new": "COMO NUEVO"
    }

    TRANSMISSION_FILL = ["manual", "automatic", "semi-automatic"]

    def __init__(self, input_path: str, output_path: str):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)
        self.df = None
        self.stats = {}

    # ============================================================
    #               CARGA Y FILTROS BÁSICOS
    # ============================================================

    def load_data(self):
        logger.info(f"Cargando datos desde: {self.input_path}")

        if not self.input_path.exists():
            raise FileNotFoundError(f"No se encuentra el archivo: {self.input_path}")

        self.df = pd.read_csv(self.input_path, low_memory=False)
        self.stats["original_records"] = len(self.df)

        logger.info(f"✓ Cargados {len(self.df):,} registros")

        # Mantener solo columnas existentes
        available = [c for c in self.REQUIRED_COLS if c in self.df.columns]
        self.df = self.df[available]

        return self.df

    def remove_duplicates(self):
        before = len(self.df)
        self.df.drop_duplicates(subset=["id"], inplace=True)
        self.stats["duplicates_removed"] = before - len(self.df)
        logger.info(f"✓ Eliminados {before - len(self.df):,} duplicados")

    def handle_missing_values(self):
        before = len(self.df)
        self.df.dropna(subset=["price", "year", "manufacturer", "model", "fuel"], inplace=True)
        self.stats["missing_removed"] = before - len(self.df)
        logger.info(f"✓ Registros inválidos eliminados: {before - len(self.df):,}")

    def filter_price(self):
        before = len(self.df)
        self.df = self.df[(self.df["price"] >= self.PRICE_MIN) & (self.df["price"] <= self.PRICE_MAX)]
        self.stats["price_filtered"] = before - len(self.df)
        logger.info("✓ Filtro de precios aplicado")

    def filter_year(self):
        before = len(self.df)
        self.df = self.df[(self.df["year"] >= self.YEAR_MIN) & (self.df["year"] <= self.YEAR_MAX)]
        self.stats["year_filtered"] = before - len(self.df)

    def filter_odometer(self):
        before = len(self.df)
        self.df = self.df[(self.df["odometer"].notna()) & (self.df["odometer"] <= self.ODOMETER_MAX)]
        self.stats["odometer_filtered"] = before - len(self.df)

    # ============================================================
    #               MEJORAS NUEVAS AÑADIDAS
    # ============================================================

    def assign_spanish_provinces(self):
        """Asignar provincia española aleatoria"""
        self.df["provincia"] = np.random.choice(self.PROVINCIAS, size=len(self.df))
        logger.info("✓ Provincias españolas asignadas")

    def clean_transmission(self):
        """Rellenar transmisiones vacías"""
        def fix(x):
            if pd.isna(x) or x in ["", "unknown"]:
                return random.choice(self.TRANSMISSION_FILL)
            return x.lower()

        self.df["transmission"] = self.df["transmission"].apply(fix)
        logger.info("✓ Transmisiones corregidas")

    def normalize_text_uppercase(self):
        """Convertir fabricante y modelo a mayúsculas completas"""

        def norm(x):
            if pd.isna(x):
                return ""
            return str(x).replace("-", " ").replace("_", " ").strip().upper()

        self.df["manufacturer"] = self.df["manufacturer"].apply(norm)
        self.df["model"] = self.df["model"].apply(norm)

        logger.info("✓ Fabricante y modelo convertidos a MAYÚSCULAS")

    def translate_condition(self):
        """Traducir condición a español"""

        def translate(x):
            x = str(x).lower()
            return self.CONDITION_MAPPING.get(x, "—")

        self.df["condition"] = self.df["condition"].apply(translate)
        logger.info("✓ Condición traducida al español")

    def classify_sale_type(self):
        """Clasificar en NUEVO / KM0 / OCASIÓN"""

        def classify(row):
            if row["year"] >= 2024 and row["odometer"] == 0:
                return "NUEVO"
            if row["year"] >= 2022 and row["odometer"] < 5000:
                return "KM0"
            return "OCASIÓN"

        self.df["tipo_venta"] = self.df.apply(classify, axis=1)
        logger.info("✓ Clasificación tipo_venta creada")

    def remove_us_columns(self):
        """Eliminar columnas no deseadas de USA"""
        remove_cols = ["region", "state", "lat", "long"]
        self.df.drop(columns=remove_cols, errors="ignore", inplace=True)
        logger.info("✓ Columnas USA eliminadas")

    # ============================================================
    #               FINALIZAR Y EXPORTAR
    # ============================================================

    def convert_types(self):
        self.df["price"] = self.df["price"].astype(int)
        self.df["year"] = self.df["year"].astype(int)
        self.df["odometer"] = self.df["odometer"].astype(int)

    def save_clean_data(self):
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.df.to_csv(self.output_path, index=False)
        logger.info(f"✓ Guardado dataset limpio en {self.output_path}")

    def clean(self):
        logger.info("🚀 Iniciando proceso de limpieza…")

        self.load_data()
        self.remove_duplicates()
        self.handle_missing_values()
        self.filter_price()
        self.filter_year()
        self.filter_odometer()

        # Mejoras nuevas:
        self.assign_spanish_provinces()
        self.clean_transmission()
        self.normalize_text_uppercase()
        self.translate_condition()
        self.classify_sale_type()
        self.remove_us_columns()

        self.convert_types()
        self.save_clean_data()

        logger.info("🎉 Dataset limpio COMPLETADO")
        return self.df


def main():
    input_path = "/Users/ariel/UNI UAX/Uni25_26/1ºcuatri/MAI/MAI FINAL/data/vehicles.csv"
    output_path = "/Users/ariel/UNI UAX/Uni25_26/1ºcuatri/MAI/MAI FINAL/data/vehicles_clean_pro.csv"

    cleaner = VehicleDataCleaner(input_path, output_path)
    df = cleaner.clean()

    print(df.head())


if __name__ == "__main__":
    main()