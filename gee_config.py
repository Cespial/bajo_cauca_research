import ee
import os
from dotenv import load_dotenv

load_dotenv()

# Inicializar Earth Engine
try:
    ee.Initialize(project=os.getenv('GEE_PROJECT_ID'))
    print(f"GEE inicializado: {os.getenv('GEE_PROJECT_ID')}")
except Exception as e:
    print(f"Error GEE: {e}")
    raise

# ============================================================
# AREA DE ESTUDIO: Bajo Cauca Antioqueno (6 municipios)
# ============================================================

# Bounding box para la subregion del Bajo Cauca Antioqueno
# West: -75.65 (western Caceres/Taraza)
# East: -74.55 (eastern El Bagre/Zaragoza)
# South: 7.05 (southern Taraza/Zaragoza)
# North: 8.35 (northern Nechi/Caucasia)
STUDY_AREA_BBOX = ee.Geometry.Rectangle([-75.65, 7.05, -74.55, 8.35])

# Municipios del Bajo Cauca Antioqueno (todos en Antioquia)
MUNICIPIOS = {
    'bajo_cauca': [
        'Caucasia',    # Capital subregional, sobre rio Cauca
        'Caceres',     # Occidental, confluencia Man-Cauca
        'El Bagre',    # Oriental, sobre rio Nechi (epicentro minero)
        'Nechi',       # Nororiental, confluencia Cauca-Nechi
        'Taraza',      # Suroccidental, zona montanosa
        'Zaragoza',    # Suroriental, sobre rio Nechi
    ],
}

# ============================================================
# PERIODOS DE ANALISIS (same 4 periods for cross-regional comparability)
# ============================================================

PERIODS = {
    'pre_acuerdo': {
        'label': 'T1: Pre-Agreement (active conflict)',
        'map_year': 2013,
        'start': '2012-01-01',
        'end': '2014-12-31',
        'context': 'Havana negotiations; Bloque Mineros legacy; FARC/ELN presence; mining expansion'
    },
    'transicion': {
        'label': 'T2: Transition (post-ceasefire)',
        'map_year': 2016,
        'start': '2015-01-01',
        'end': '2017-06-30',
        'context': 'Peace agreement; FARC demobilization; AGC vs Caparrapos; mining boom; gold price surge'
    },
    'post_acuerdo_1': {
        'label': 'T3: Early post-agreement',
        'map_year': 2020,
        'start': '2019-01-01',
        'end': '2021-06-30',
        'context': 'PDET implementation; COVID-19; gold price record; EVOA expansion; coca increase'
    },
    'post_acuerdo_2': {
        'label': 'T4: Recent post-agreement',
        'map_year': 2024,
        'start': '2023-01-01',
        'end': '2024-12-31',
        'context': 'Petro government; Paz Total; mining formalization efforts; mercury regulation; Minamata'
    }
}

# ============================================================
# COLECCIONES SATELITALES GEE
# ============================================================

COLLECTIONS = {
    'landsat8': 'LANDSAT/LC08/C02/T1_L2',
    'landsat9': 'LANDSAT/LC09/C02/T1_L2',
    'sentinel2': 'COPERNICUS/S2_SR_HARMONIZED',
    'modis_ndvi': 'MODIS/061/MOD13Q1',
    'modis_lst': 'MODIS/061/MOD11A2',
    'chirps': 'UCSB-CHG/CHIRPS/DAILY',
    'era5': 'ECMWF/ERA5_LAND/MONTHLY_AGGR',
    'srtm': 'USGS/SRTMGL1_003',
    'hansen': 'UMD/hansen/global_forest_change_2024_v1_12',
    'jrc_water': 'JRC/GSW1_4/GlobalSurfaceWater',
    'worldpop': 'WorldPop/GP/100m/pop',
    'ghsl': 'JRC/GHSL/P2023A/GHS_SMOD_V2-0',
    'soilgrids': 'OpenLandMap/SOL/SOL_CLAY-WFRACTION_USDA-3A1A1A_M/v02',
    # No mangrove dataset needed — Bajo Cauca is inland
    # Mining areas detected via spectral indices (BSI+NDVI+MNDWI+river proximity)
}

# ============================================================
# CLASES LULC (8 clases — includes Mining areas for Bajo Cauca)
# ============================================================

LULC_CLASSES = {
    1: {'name': 'Dense forest', 'color': '#006400', 'description': 'Canopy >60%, bh-T Nechi basin'},
    2: {'name': 'Secondary forest', 'color': '#32CD32', 'description': 'Canopy 30-60%, succession/regrowth'},
    3: {'name': 'Pastures', 'color': '#FFD700', 'description': 'Cattle ranching, natural/improved grasses'},
    4: {'name': 'Crops', 'color': '#FF8C00', 'description': 'Coca, rice, cacao, mixed crops'},
    5: {'name': 'Water', 'color': '#0000FF', 'description': 'Cauca River, Nechi, cienagas, wetlands'},
    6: {'name': 'Urban', 'color': '#FF0000', 'description': 'Caucasia, El Bagre, towns'},
    7: {'name': 'Bare soil', 'color': '#8B4513', 'description': 'Exposed areas, roads, erosion'},
    8: {'name': 'Mining areas', 'color': '#9400D3', 'description': 'Alluvial gold (EVOA), tailings, dredge pits'},
}

N_CLASSES = len(LULC_CLASSES)

# ============================================================
# PARAMETROS RANDOM FOREST
# ============================================================

RF_PARAMS = {
    'numberOfTrees': 500,
    'minLeafPopulation': 5,
    'bagFraction': 0.632,
    'seed': 42,
}

# ============================================================
# BANDAS E INDICES ESPECTRALES
# ============================================================

# Mapeo de bandas Landsat 8/9
LANDSAT_BANDS = {
    'blue': 'SR_B2',
    'green': 'SR_B3',
    'red': 'SR_B4',
    'nir': 'SR_B5',
    'swir1': 'SR_B6',
    'swir2': 'SR_B7',
}

# Mapeo de bandas Sentinel-2
SENTINEL_BANDS = {
    'blue': 'B2',
    'green': 'B3',
    'red': 'B4',
    'nir': 'B8',
    'swir1': 'B11',
    'swir2': 'B12',
}

# Indices espectrales a calcular
SPECTRAL_INDICES = ['NDVI', 'EVI', 'NDWI', 'NDBI', 'BSI', 'NBR', 'SAVI', 'MNDWI']

# ============================================================
# PARAMETROS LANDTRENDR
# ============================================================

LANDTRENDR_PARAMS = {
    'maxSegments': 6,
    'spikeThreshold': 0.9,
    'vertexCountOvershoot': 3,
    'preventOneYearRecovery': True,
    'recoveryThreshold': 0.25,
    'pvalThreshold': 0.05,
    'bestModelProportion': 0.75,
    'minObservationsNeeded': 6,
}

# ============================================================
# POOLS DE CARBONO (Mg C/ha) - Tier 2 Bosque humedo tropical (bh-T), Nechi basin
# Sources: Alvarez et al. 2012, Phillips et al. 2019, IDEAM IFN Colombia
# ============================================================

CARBON_POOLS = {
    1: {'c_above': 140, 'c_above_se': 18, 'c_below': 35, 'c_below_se': 9,
        'c_soil': 60, 'c_soil_se': 14, 'c_dead': 20, 'c_dead_se': 5},  # Dense tropical humid (bh-T)
    2: {'c_above': 60, 'c_above_se': 14, 'c_below': 15, 'c_below_se': 4,
        'c_soil': 52, 'c_soil_se': 11, 'c_dead': 9, 'c_dead_se': 3},   # Secondary forest
    3: {'c_above': 5, 'c_above_se': 2, 'c_below': 3, 'c_below_se': 1,
        'c_soil': 35, 'c_soil_se': 8, 'c_dead': 0.5, 'c_dead_se': 0.3},  # Pastures
    4: {'c_above': 10, 'c_above_se': 3, 'c_below': 2, 'c_below_se': 1,
        'c_soil': 36, 'c_soil_se': 8, 'c_dead': 0.5, 'c_dead_se': 0.3},  # Crops (coca, rice, cacao)
    5: {'c_above': 0, 'c_above_se': 0, 'c_below': 0, 'c_below_se': 0,
        'c_soil': 0, 'c_soil_se': 0, 'c_dead': 0, 'c_dead_se': 0},      # Water
    6: {'c_above': 2, 'c_above_se': 1, 'c_below': 0, 'c_below_se': 0,
        'c_soil': 18, 'c_soil_se': 5, 'c_dead': 0, 'c_dead_se': 0},      # Urban
    7: {'c_above': 0, 'c_above_se': 0, 'c_below': 0, 'c_below_se': 0,
        'c_soil': 15, 'c_soil_se': 4, 'c_dead': 0, 'c_dead_se': 0},      # Bare soil
    8: {'c_above': 0, 'c_above_se': 0, 'c_below': 0, 'c_below_se': 0,
        'c_soil': 5, 'c_soil_se': 3, 'c_dead': 0, 'c_dead_se': 0},       # Mining: severely disturbed soil
}

print("Configuracion completa cargada")
print(f"  Area de estudio: Bajo Cauca Antioqueno ({len(sum(MUNICIPIOS.values(), []))} municipios)")
print(f"  Periodos: {len(PERIODS)}")
print(f"  Clases LULC: {len(LULC_CLASSES)} (including Mining areas)")
print(f"  Colecciones GEE: {len(COLLECTIONS)}")
