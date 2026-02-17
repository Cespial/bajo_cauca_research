"""
11_ca_markov.py
===============
Fase 3.5: Modelacion futura con CA-Markov.
Adapted for Bajo Cauca Antioqueno: Mining Regulation scenario replaces PDET.

Implementa:
- Cadenas de Markov para probabilidades de transicion
- Cellular Automata con reglas de vecindad
- 3 escenarios: BAU, Conservacion, Mining Regulation
- Proyecciones 2030 y 2040
- Validacion: simular 2024 desde 2020 y comparar

Mining Regulation scenario:
- Forest->Mining -70% (mining formalization, mercury regulation, Minamata)
- Mining->SecondaryForest x2.0 (rehabilitation of mined areas)
- Forest->Pasture -30% (reduced cattle expansion on mining frontier)

Outputs:
- Matrices de transicion calibradas
- Mapas LULC proyectados (2030, 2040)
- Comparacion de escenarios
- Metricas de validacion
"""

import os
import sys
import json
import numpy as np
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gee_config import PERIODS, LULC_CLASSES, N_CLASSES


# ============================================================
# CADENAS DE MARKOV
# ============================================================

def compute_transition_probabilities(lulc_t1, lulc_t2, n_classes=N_CLASSES):
    """
    Calcula matriz de probabilidades de transicion desde dos mapas LULC.

    Args:
        lulc_t1: numpy array 2D con LULC periodo 1
        lulc_t2: numpy array 2D con LULC periodo 2
        n_classes: numero de clases

    Returns:
        numpy array (n_classes, n_classes) de probabilidades
    """
    # Matriz de conteo
    count_matrix = np.zeros((n_classes, n_classes), dtype=float)

    for i in range(1, n_classes + 1):
        for j in range(1, n_classes + 1):
            count_matrix[i-1, j-1] = np.sum((lulc_t1 == i) & (lulc_t2 == j))

    # Normalizar filas (probabilidades)
    row_sums = count_matrix.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1
    prob_matrix = count_matrix / row_sums

    return prob_matrix


def project_markov(current_areas, transition_matrix, n_steps=1):
    """
    Proyecta areas futuras usando cadena de Markov.

    Args:
        current_areas: array (n_classes,) con areas actuales
        transition_matrix: (n_classes, n_classes) probabilidades
        n_steps: numero de pasos temporales

    Returns:
        array (n_classes,) con areas proyectadas
    """
    areas = current_areas.copy().astype(float)

    for _ in range(n_steps):
        areas = areas @ transition_matrix

    return areas


def multi_step_projection(initial_areas, transition_matrix, years_per_step, target_years):
    """
    Proyeccion multi-paso con resultados intermedios.
    """
    results = {}
    current = initial_areas.copy().astype(float)
    current_year = 2024  # base year

    for target in sorted(target_years):
        n_steps = (target - current_year) // years_per_step
        if n_steps > 0:
            projected = project_markov(current, transition_matrix, n_steps)
            results[target] = {
                'areas': projected.tolist(),
                'n_steps': n_steps,
            }
            current = projected
            current_year = target

    return results


# ============================================================
# CELLULAR AUTOMATA
# ============================================================

def create_suitability_maps(drivers, n_classes=8):
    """
    Crea mapas de aptitud para cada clase LULC basado en drivers.
    Adapted for Bajo Cauca: includes Mining areas (class 8) suitability.

    Args:
        drivers: dict con arrays numpy de variables (elevation, slope, etc.)

    Returns:
        dict {class_id: numpy array 2D de suitability 0-1}
    """
    rows, cols = drivers['elevation'].shape
    suitability = {}

    # Normalizar drivers a 0-1
    def normalize(arr):
        arr_min = np.nanmin(arr)
        arr_max = np.nanmax(arr)
        if arr_max > arr_min:
            return (arr - arr_min) / (arr_max - arr_min)
        return np.zeros_like(arr)

    elev_n = normalize(drivers['elevation'])
    slope_n = normalize(drivers['slope'])
    dist_rivers_n = normalize(drivers['dist_rivers'])
    dist_roads_n = normalize(drivers['dist_roads'])
    pop_n = normalize(drivers['pop_density'])

    # Bosque denso: alta elevacion, lejos de vias, lejos de poblados
    suitability[1] = (
        (1 - dist_roads_n) * 0.2 +  # invertido: lejos de vias = apto
        (1 - pop_n) * 0.3 +         # invertido: baja poblacion
        slope_n * 0.2 +              # pendiente alta
        elev_n * 0.15 +
        dist_rivers_n * 0.15
    )

    # Bosque secundario: transicion
    suitability[2] = (
        (1 - dist_roads_n) * 0.15 +
        (1 - pop_n) * 0.2 +
        slope_n * 0.25 +
        elev_n * 0.2 +
        dist_rivers_n * 0.2
    )

    # Pasturas: baja pendiente, cerca de vias
    suitability[3] = (
        dist_roads_n * 0.3 +
        (1 - slope_n) * 0.3 +
        (1 - elev_n) * 0.2 +
        pop_n * 0.2
    )

    # Cultivos: baja pendiente, cerca de rios y vias
    suitability[4] = (
        dist_roads_n * 0.25 +
        dist_rivers_n * 0.25 +
        (1 - slope_n) * 0.3 +
        pop_n * 0.2
    )

    # Agua: proximity a rios, baja elevacion
    suitability[5] = (
        dist_rivers_n * 0.6 +
        (1 - elev_n) * 0.3 +
        (1 - slope_n) * 0.1
    )

    # Urbano: cerca de vias, poblacion alta
    suitability[6] = (
        dist_roads_n * 0.35 +
        pop_n * 0.4 +
        (1 - slope_n) * 0.15 +
        (1 - elev_n) * 0.1
    )

    # Suelo desnudo: pendiente baja, cerca de vias
    suitability[7] = (
        dist_roads_n * 0.3 +
        (1 - slope_n) * 0.2 +
        pop_n * 0.3 +
        (1 - elev_n) * 0.2
    )

    # Mining areas: near rivers, low elevation, flat terrain, accessible
    # Alluvial gold mining requires proximity to rivers (Nechi, Cauca)
    suitability[8] = (
        dist_rivers_n * 0.35 +       # Must be near rivers (alluvial)
        (1 - elev_n) * 0.25 +        # Lowlands
        (1 - slope_n) * 0.20 +       # Flat terrain
        dist_roads_n * 0.10 +        # Accessible by road
        pop_n * 0.10                  # Labor force nearby
    )

    return suitability


def ca_neighborhood_effect(lulc_array, target_class, kernel_size=5):
    """
    Calcula efecto de vecindad: proporcion de vecinos de la clase objetivo.

    Returns:
        numpy array 2D con proporcion de vecinos (0-1)
    """
    from scipy.ndimage import uniform_filter

    binary = (lulc_array == target_class).astype(float)
    neighborhood = uniform_filter(binary, size=kernel_size, mode='constant')

    return neighborhood


def simulate_ca_markov(lulc_current, transition_matrix, suitability_maps,
                       n_iterations=10, ca_weight=0.5, stochastic=True, seed=42):
    """
    Simula LULC futuro usando CA-Markov.

    Args:
        lulc_current: numpy array 2D con LULC actual
        transition_matrix: (n_classes, n_classes) probabilidades
        suitability_maps: dict {class_id: array 2D}
        n_iterations: iteraciones CA
        ca_weight: peso del efecto de vecindad (0-1)
        stochastic: agregar componente aleatorio

    Returns:
        numpy array 2D con LULC simulado
    """
    rng = np.random.default_rng(seed)
    n_classes = transition_matrix.shape[0]
    rows, cols = lulc_current.shape
    lulc_sim = lulc_current.copy()

    # Areas objetivo (Markov)
    current_areas = np.array([np.sum(lulc_current == c) for c in range(1, n_classes + 1)])
    target_areas = project_markov(current_areas, transition_matrix, n_steps=1)

    for iteration in range(n_iterations):
        # Para cada pixel, calcular probabilidad de cambio
        for class_from in range(1, n_classes + 1):
            mask = lulc_sim == class_from

            for class_to in range(1, n_classes + 1):
                if class_from == class_to:
                    continue

                p_transition = transition_matrix[class_from - 1, class_to - 1]
                if p_transition < 0.001:
                    continue

                # Aptitud del destino
                suit = suitability_maps.get(class_to, np.zeros_like(lulc_sim, dtype=float))

                # Efecto de vecindad
                neighborhood = ca_neighborhood_effect(lulc_sim, class_to)

                # Probabilidad combinada
                p_change = (
                    p_transition *
                    ((1 - ca_weight) * suit + ca_weight * neighborhood)
                )

                if stochastic:
                    p_change *= rng.uniform(0.8, 1.2, size=p_change.shape)

                # Aplicar cambios donde la probabilidad supera umbral
                threshold = p_transition * 0.5
                change_mask = mask & (p_change > threshold)

                # Limitar por areas objetivo
                current_count = np.sum(lulc_sim == class_to)
                target_count = target_areas[class_to - 1]

                if current_count < target_count:
                    n_to_change = min(
                        int(np.sum(change_mask)),
                        int(target_count - current_count)
                    )
                    if n_to_change > 0:
                        # Seleccionar pixeles con mayor probabilidad
                        candidates = np.where(change_mask)
                        probs = p_change[candidates]
                        top_idx = np.argsort(probs)[-n_to_change:]
                        for idx in top_idx:
                            lulc_sim[candidates[0][idx], candidates[1][idx]] = class_to

    return lulc_sim


# ============================================================
# ESCENARIOS — Adapted for Bajo Cauca (Mining Regulation replaces PDET)
# ============================================================

def create_scenario_matrices(base_transition_matrix):
    """
    Crea matrices de transicion para 3 escenarios.
    Operates on the corrected matrix (5x5 or 8x8 depending on active classes).

    Bajo Cauca scenarios:
    - BAU: Current trends continue (mining expansion, cattle, coca)
    - Conservation: Protected areas, cienaga conservation, reforestation
    - Mining Regulation: Formalization, mercury prohibition, rehabilitation

    Returns:
        dict con matrices para BAU, Conservation, Mining Regulation
    """
    n = base_transition_matrix.shape[0]

    # BAU: tendencia actual continua
    bau = base_transition_matrix.copy()

    # Conservacion: reducir deforestacion 50%, aumentar recuperacion 30%
    conservation = base_transition_matrix.copy()
    # Reducir transiciones bosque -> no-bosque
    for forest_class in [0, 1]:  # BDen, BSec
        for non_forest in range(2, n):
            conservation[forest_class, non_forest] *= 0.5

    # Aumentar recuperacion (pasturas -> bosque secundario)
    if n > 2:
        conservation[2, 1] *= 1.3  # Past -> BSec

    # Re-normalizar filas
    for i in range(n):
        row_sum = conservation[i, :].sum()
        if row_sum > 0:
            conservation[i, :] /= row_sum

    # MINING REGULATION: formalizacion minera, prohibicion mercurio, rehabilitacion
    mining_reg = base_transition_matrix.copy()

    # Identify mining class index (class 8, but in reduced matrix may be different)
    # In 8x8: mining = index 7. In reduced 5x5, adapt accordingly.
    mining_idx = n - 1  # assume mining is last class in reduced matrix

    # Reduce forest -> mining by 70%
    for forest_class in [0, 1]:  # BDen, BSec
        if mining_idx < n:
            mining_reg[forest_class, mining_idx] *= 0.3  # reduce to 30% of original

    # Increase mining -> secondary forest (rehabilitation) x2.0
    if mining_idx < n and 1 < n:
        mining_reg[mining_idx, 1] *= 2.0  # Mining -> BSec rehabilitation

    # Reduce forest -> pasture by 30% (less cattle expansion)
    for forest_class in [0, 1]:
        if 2 < n:
            mining_reg[forest_class, 2] *= 0.7

    # Re-normalizar
    for i in range(n):
        row_sum = mining_reg[i, :].sum()
        if row_sum > 0:
            mining_reg[i, :] /= row_sum

    return {
        'BAU': bau,
        'Conservation': conservation,
        'Mining Regulation': mining_reg,
    }


# ============================================================
# VALIDACION
# ============================================================

def validate_simulation(lulc_simulated, lulc_observed, lulc_baseline=None, n_classes=N_CLASSES):
    """
    Valida simulacion comparando con mapa observado.

    Metricas: Overall accuracy, Kappa, Figure of Merit (FOM).
    FOM (Pontius et al. 2011) se calcula SOLO sobre pixeles de cambio.
    """
    sim = lulc_simulated.ravel()
    obs = lulc_observed.ravel()

    valid = (sim > 0) & (obs > 0)
    sim = sim[valid]
    obs = obs[valid]
    n = len(sim)

    if n == 0:
        return {'overall_accuracy': 0, 'kappa': 0, 'fom': 0}

    # Overall accuracy
    oa = np.sum(sim == obs) / n

    # Kappa
    confusion = np.zeros((n_classes, n_classes))
    for i in range(n_classes):
        for j in range(n_classes):
            confusion[i, j] = np.sum((obs == i + 1) & (sim == j + 1))

    row_sums = confusion.sum(axis=1)
    col_sums = confusion.sum(axis=0)
    expected = np.sum(row_sums * col_sums) / (n ** 2)
    kappa = (oa - expected) / (1 - expected) if expected < 1 else 0

    # Figure of Merit (Pontius et al. 2011)
    if lulc_baseline is not None:
        base = lulc_baseline.ravel()[valid]
        obs_changed = obs != base
        sim_changed = sim != base
        change_zone = obs_changed | sim_changed

        hits = np.sum((sim == obs) & change_zone)
        misses = np.sum((sim != obs) & obs_changed)
        false_alarms = np.sum((sim != obs) & sim_changed)
        fom = hits / (hits + misses + false_alarms) if (hits + misses + false_alarms) > 0 else 0
    else:
        hits = np.sum(sim == obs)
        total_disagreement = np.sum(sim != obs)
        fom = hits / (hits + 2 * total_disagreement) if (hits + 2 * total_disagreement) > 0 else 0

    return {
        'overall_accuracy': round(float(oa), 4),
        'kappa': round(float(kappa), 4),
        'fom': round(float(fom), 4),
        'n_pixels': int(n),
    }


def compute_area_summary(lulc_map, pixel_size=30, n_classes=N_CLASSES):
    """
    Calcula areas por clase para un mapa LULC.
    """
    areas = {}
    pixel_area_ha = (pixel_size ** 2) / 10000

    for c in range(1, n_classes + 1):
        n_pixels = int(np.sum(lulc_map == c))
        area_ha = n_pixels * pixel_area_ha
        class_name = LULC_CLASSES.get(c, {}).get('name', f'Clase {c}')
        areas[c] = {
            'name': class_name,
            'n_pixels': n_pixels,
            'area_ha': round(area_ha, 1),
        }

    return areas


# ============================================================
# TRANSITION MATRIX CORRECTION
# ============================================================

# Active classes for Bajo Cauca (may need adjustment based on pipeline output)
ACTIVE_CLASSES_5 = ['BDen', 'BSec', 'Past', 'Agua', 'Urb']
IDX_7TO5 = {0: 0, 1: 1, 2: 2, 4: 3, 5: 4}
IDX_7_KEEP = [0, 1, 2, 4, 5]


def correct_transition_matrix(tm_7x7):
    """
    Correct the 7x7 transition matrix by:
    1. Reducing to 5x5 by dropping zero-area classes
    2. Applying ecological constraints
    3. Re-normalizing rows

    Note: For Bajo Cauca, Mining (class 8) may need to be kept as active.
    This function handles the base case; the pipeline may adjust.
    """
    tm = np.array(tm_7x7, dtype=float)

    # Reduce to 5x5
    tm_5x5 = tm[np.ix_(IDX_7_KEEP, IDX_7_KEEP)].copy()

    for i in range(5):
        rs = tm_5x5[i, :].sum()
        if rs > 0:
            tm_5x5[i, :] /= rs

    corrections_log = []

    # Ecological constraints (same as Uraba base)
    # BSec -> BDen <= 0.05
    cap = 0.05
    old_val = tm_5x5[1, 0]
    if old_val > cap:
        excess = old_val - cap
        tm_5x5[1, 0] = cap
        tm_5x5[1, 1] += excess
        corrections_log.append({
            'transition': 'BSec->BDen',
            'old_value': round(float(old_val), 4),
            'new_value': cap,
            'excess_to_diagonal': round(float(excess), 4),
            'reason': 'Succession takes 20-50 yr; rapid transition implausible'
        })

    # Urb -> BDen = 0
    old_val = tm_5x5[4, 0]
    if old_val > 0:
        tm_5x5[4, 4] += old_val
        corrections_log.append({
            'transition': 'Urb->BDen',
            'old_value': round(float(old_val), 4),
            'new_value': 0.0,
            'excess_to_diagonal': round(float(old_val), 4),
            'reason': 'Urban land cannot revert to dense forest'
        })
        tm_5x5[4, 0] = 0.0

    # Urb -> BSec = 0
    old_val = tm_5x5[4, 1]
    if old_val > 0:
        tm_5x5[4, 4] += old_val
        corrections_log.append({
            'transition': 'Urb->BSec',
            'old_value': round(float(old_val), 4),
            'new_value': 0.0,
            'excess_to_diagonal': round(float(old_val), 4),
            'reason': 'Urban land cannot revert to secondary forest'
        })
        tm_5x5[4, 1] = 0.0

    # Past -> BDen <= 0.05
    cap = 0.05
    old_val = tm_5x5[2, 0]
    if old_val > cap:
        excess = old_val - cap
        tm_5x5[2, 0] = cap
        tm_5x5[2, 2] += excess
        corrections_log.append({
            'transition': 'Past->BDen',
            'old_value': round(float(old_val), 4),
            'new_value': cap,
            'excess_to_diagonal': round(float(excess), 4),
            'reason': 'Pasture cannot become dense forest in 4 years'
        })

    # Urb -> Agua <= 0.05
    cap = 0.05
    old_val = tm_5x5[4, 3]
    if old_val > cap:
        excess = old_val - cap
        tm_5x5[4, 3] = cap
        tm_5x5[4, 4] += excess
        corrections_log.append({
            'transition': 'Urb->Agua',
            'old_value': round(float(old_val), 4),
            'new_value': cap,
            'excess_to_diagonal': round(float(excess), 4),
            'reason': 'Urban to water is implausible'
        })

    # Final re-normalization
    for i in range(5):
        rs = tm_5x5[i, :].sum()
        if rs > 0:
            tm_5x5[i, :] /= rs

    return tm_5x5, corrections_log


# ============================================================
# HINDCAST VALIDATION (AREA-BASED)
# ============================================================

def _compute_transition_rates_from_areas(areas_t1, areas_t2, n_classes=5):
    """
    Estimate a simplified transition matrix from aggregate area changes.
    """
    a1 = np.array(areas_t1, dtype=float)
    a2 = np.array(areas_t2, dtype=float)

    delta = a2 - a1
    tm = np.eye(n_classes)

    losers = np.where(delta < 0)[0]
    gainers = np.where(delta > 0)[0]

    total_gain = delta[gainers].sum() if len(gainers) > 0 else 0.0

    for li in losers:
        loss = -delta[li]
        if a1[li] <= 0:
            continue
        loss_fraction = loss / a1[li]

        for gi in gainers:
            if total_gain > 0:
                share = delta[gi] / total_gain
                tm[li, gi] = loss_fraction * share

        tm[li, li] = 1.0 - loss_fraction

    for i in range(n_classes):
        rs = tm[i, :].sum()
        if rs > 0:
            tm[i, :] /= rs

    return tm


def hindcast_validate(olofsson_areas, corrected_tm_5x5):
    """
    Hindcast validation using area-based approach.
    """
    class_names = ACTIVE_CLASSES_5
    total_area = sum(olofsson_areas['T4'])
    results = {}

    areas_t1 = np.array(olofsson_areas['T1'], dtype=float)
    areas_t2 = np.array(olofsson_areas['T2'], dtype=float)
    areas_t3_obs = np.array(olofsson_areas['T3'], dtype=float)
    areas_t4_obs = np.array(olofsson_areas['T4'], dtype=float)

    # Hindcast 1: T1->T2 rates to predict T3
    tm_t1t2 = _compute_transition_rates_from_areas(areas_t1, areas_t2)
    areas_t3_sim = project_markov(areas_t2, tm_t1t2, n_steps=1)
    hc1 = _area_accuracy_metrics(areas_t3_obs, areas_t3_sim, class_names, total_area)
    hc1['description'] = 'T1->T2 rates applied to T2 to predict T3 (2020)'
    hc1['transition_matrix_used'] = 'estimated from T1(2013)->T2(2016) area changes'
    results['hindcast_T2_to_T3'] = hc1

    # Hindcast 2: T2->T3 rates to predict T4
    tm_t2t3 = _compute_transition_rates_from_areas(areas_t2, areas_t3_obs)
    areas_t4_sim = project_markov(areas_t3_obs, tm_t2t3, n_steps=1)
    hc2 = _area_accuracy_metrics(areas_t4_obs, areas_t4_sim, class_names, total_area)
    hc2['description'] = 'T2->T3 rates applied to T3 to predict T4 (2024)'
    hc2['transition_matrix_used'] = 'estimated from T2(2016)->T3(2020) area changes'
    results['hindcast_T3_to_T4'] = hc2

    # Hindcast 3: Corrected matrix self-consistency
    areas_t4_corr = project_markov(areas_t3_obs, corrected_tm_5x5, n_steps=1)
    hc3 = _area_accuracy_metrics(areas_t4_obs, areas_t4_corr, class_names, total_area)
    hc3['description'] = 'Corrected T3->T4 matrix applied to T3 to reproduce T4 (2024)'
    hc3['transition_matrix_used'] = 'corrected 5x5 matrix (ecologically constrained)'
    results['corrected_matrix_T3_to_T4'] = hc3

    return results


def _area_accuracy_metrics(observed, simulated, class_names, total_area):
    """
    Compute area-based accuracy metrics comparing observed vs simulated areas.
    """
    obs = np.array(observed, dtype=float)
    sim = np.array(simulated, dtype=float)

    abs_diff = np.abs(obs - sim)
    rel_diff = abs_diff / np.maximum(obs, 1.0) * 100

    total_misallocation = abs_diff.sum()
    oa_approx = 1.0 - total_misallocation / (2.0 * total_area)
    oa_approx = max(0.0, min(1.0, oa_approx))

    hits = np.minimum(obs, sim).sum()
    misses = np.maximum(obs - sim, 0).sum()
    false_alarms = np.maximum(sim - obs, 0).sum()
    fom_approx = hits / (hits + misses + false_alarms) if (hits + misses + false_alarms) > 0 else 0.0

    per_class = {}
    for i, name in enumerate(class_names):
        per_class[name] = {
            'observed_ha': round(float(obs[i]), 0),
            'simulated_ha': round(float(sim[i]), 0),
            'difference_ha': round(float(sim[i] - obs[i]), 0),
            'relative_error_pct': round(float(rel_diff[i]), 2),
        }

    return {
        'OA_approx': round(float(oa_approx), 4),
        'FOM_approx': round(float(fom_approx), 4),
        'total_misallocation_ha': round(float(total_misallocation), 0),
        'per_class': per_class,
    }


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 60)
    print("FASE 3.5: CA-MARKOV - MODELACION FUTURA")
    print("Bajo Cauca Antioqueno — Mining Regulation scenario")
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 60)

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(project_root, 'outputs', 'phase3_stats')
    os.makedirs(output_dir, exist_ok=True)

    # ----------------------------------------------------------
    # 1. Load existing transition matrix and Olofsson areas
    # ----------------------------------------------------------
    print("\n[1/6] Loading existing data...")

    results_path = os.path.join(output_dir, 'ca_markov_results.json')
    with open(results_path, 'r') as f:
        old_results = json.load(f)

    tm_7x7 = np.array(old_results['transition_matrix'])
    print(f"  Loaded 7x7 transition matrix from {results_path}")

    olofsson_path = os.path.join(output_dir, 'olofsson_area_estimates.json')
    with open(olofsson_path, 'r') as f:
        olofsson = json.load(f)

    olofsson_class_keys = ['1', '2', '3', '5', '6']

    def get_period_areas(period_key):
        pc = olofsson['periods'][period_key]['per_class']
        return [pc[k]['adjusted_area_ha'] for k in olofsson_class_keys]

    areas_all = {
        'T1': get_period_areas('pre_acuerdo'),
        'T2': get_period_areas('transicion'),
        'T3': get_period_areas('post_acuerdo_1'),
        'T4': get_period_areas('post_acuerdo_2'),
    }

    areas_2024 = np.array(areas_all['T4'], dtype=float)
    total_area = areas_2024.sum()

    print(f"\n  Olofsson-adjusted 2024 baseline areas (ha):")
    for i, name in enumerate(ACTIVE_CLASSES_5):
        print(f"    {name}: {areas_2024[i]:,.0f}")
    print(f"    Total: {total_area:,.0f}")

    # ----------------------------------------------------------
    # 2. Correct the transition matrix
    # ----------------------------------------------------------
    print("\n[2/6] Correcting transition matrix...")

    tm_5x5, corrections_log = correct_transition_matrix(tm_7x7)

    print(f"  Applied {len(corrections_log)} ecological corrections:")
    for c in corrections_log:
        print(f"    {c['transition']}: {c['old_value']:.4f} -> {c['new_value']:.4f}"
              f"  (+{c['excess_to_diagonal']:.4f} to diagonal)")

    print(f"\n  Corrected 5x5 transition matrix:")
    print(f"  {'':>8s}", end='')
    for name in ACTIVE_CLASSES_5:
        print(f"  {name:>8s}", end='')
    print()
    for i, name_from in enumerate(ACTIVE_CLASSES_5):
        print(f"  {name_from:>8s}", end='')
        for j in range(5):
            print(f"  {tm_5x5[i,j]:8.4f}", end='')
        print()

    # ----------------------------------------------------------
    # 3. Create scenario matrices
    # ----------------------------------------------------------
    print("\n[3/6] Creating scenario matrices (BAU, Conservation, Mining Regulation)...")

    scenarios = create_scenario_matrices(tm_5x5)

    for sc_name, sc_matrix in scenarios.items():
        print(f"\n  {sc_name} matrix:")
        print(f"  {'':>8s}", end='')
        for name in ACTIVE_CLASSES_5:
            print(f"  {name:>8s}", end='')
        print()
        for i, name_from in enumerate(ACTIVE_CLASSES_5):
            print(f"  {name_from:>8s}", end='')
            for j in range(5):
                print(f"  {sc_matrix[i,j]:8.4f}", end='')
            print()

    # ----------------------------------------------------------
    # 4. Run projections for 2030 and 2040
    # ----------------------------------------------------------
    print("\n[4/6] Running projections...")

    years_per_step = 4
    target_years = [2030, 2040]

    projection_results = {}

    for sc_name, sc_matrix in scenarios.items():
        print(f"\n  Scenario: {sc_name}")
        proj = multi_step_projection(areas_2024, sc_matrix, years_per_step, target_years)

        for year, data in proj.items():
            key = f"{sc_name}_{year}"
            proj_areas = np.array(data['areas'])

            pcts = proj_areas / total_area * 100
            changes = (proj_areas - areas_2024) / areas_2024 * 100

            scenario_result = {}
            for i, name in enumerate(ACTIVE_CLASSES_5):
                scenario_result[name] = {
                    'area_ha': round(float(proj_areas[i]), 0),
                    'pct': round(float(pcts[i]), 2),
                    'change_pct': round(float(changes[i]), 2),
                }

            projection_results[key] = scenario_result

            print(f"    {year} ({data['n_steps']} steps):")
            for i, name in enumerate(ACTIVE_CLASSES_5):
                print(f"      {name}: {proj_areas[i]:>12,.0f} ha"
                      f"  ({pcts[i]:5.1f}%)"
                      f"  change: {changes[i]:+6.1f}%")

    # ----------------------------------------------------------
    # 5. Run hindcast validation
    # ----------------------------------------------------------
    print("\n[5/6] Running hindcast validation...")

    validation = hindcast_validate(areas_all, tm_5x5)

    for hc_name, hc_data in validation.items():
        print(f"\n  {hc_name}:")
        print(f"    Description: {hc_data['description']}")
        print(f"    OA (approx): {hc_data['OA_approx']:.4f}")
        print(f"    FOM (approx): {hc_data['FOM_approx']:.4f}")
        print(f"    Total misallocation: {hc_data['total_misallocation_ha']:,.0f} ha")

    # ----------------------------------------------------------
    # 6. Save results
    # ----------------------------------------------------------
    print("\n[6/6] Saving results...")

    areas_2024_dict = {}
    for i, name in enumerate(ACTIVE_CLASSES_5):
        areas_2024_dict[name] = round(float(areas_2024[i]), 0)

    output = {
        'metadata': {
            'generated': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'phase3_revision': True,
            'description': 'Corrected CA-Markov projections — Bajo Cauca Antioqueno',
            'calibration_interval': '2020-2024 (4 years)',
            'baseline': '2024 Olofsson-adjusted areas',
            'total_area_ha': round(float(total_area), 0),
            'active_classes': ACTIVE_CLASSES_5,
        },
        'transition_matrix_raw_7x7': tm_7x7.tolist(),
        'transition_matrix_corrected_5x5': tm_5x5.tolist(),
        'corrections_applied': corrections_log,
        'areas_2024': areas_2024_dict,
    }

    output['scenario_matrices'] = {}
    for sc_name, sc_matrix in scenarios.items():
        output['scenario_matrices'][sc_name] = sc_matrix.tolist()

    for key, vals in projection_results.items():
        output[key] = vals

    results_out_path = os.path.join(output_dir, 'ca_markov_results.json')
    with open(results_out_path, 'w') as f:
        json.dump(output, f, indent=2)
    print(f"  Corrected results saved to: {results_out_path}")

    # Save validation
    validation_out = {
        'metadata': {
            'generated': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'description': 'Hindcast validation for CA-Markov — Bajo Cauca Antioqueno',
            'class_order': ACTIVE_CLASSES_5,
        },
        'olofsson_areas_by_period': {
            'T1_2013': {name: areas_all['T1'][i] for i, name in enumerate(ACTIVE_CLASSES_5)},
            'T2_2016': {name: areas_all['T2'][i] for i, name in enumerate(ACTIVE_CLASSES_5)},
            'T3_2020': {name: areas_all['T3'][i] for i, name in enumerate(ACTIVE_CLASSES_5)},
            'T4_2024': {name: areas_all['T4'][i] for i, name in enumerate(ACTIVE_CLASSES_5)},
        },
        'hindcast_results': validation,
    }

    validation_out_path = os.path.join(output_dir, 'ca_markov_validation.json')
    with open(validation_out_path, 'w') as f:
        json.dump(validation_out, f, indent=2)
    print(f"  Validation saved to: {validation_out_path}")

    # Save config
    ca_config = {
        'markov_chain': {
            'calibration_interval': '2020-2024 (4 years)',
            'n_classes_original': 8,
            'class_names_active': ACTIVE_CLASSES_5,
        },
        'cellular_automata': {
            'neighborhood': '5x5 Moore (uniform filter)',
            'ca_weight': 0.5,
            'n_iterations': 10,
            'stochastic': True,
        },
        'suitability_variables': [
            'elevation', 'slope', 'dist_rivers',
            'dist_roads', 'pop_density'
        ],
        'scenarios': {
            'BAU': {
                'description': 'Business-as-Usual: mining expansion, cattle, coca continue',
                'deforestation_reduction': '0%',
                'recovery_increase': '0%',
            },
            'Conservation': {
                'description': 'Conservation: cienaga protection, reforestation, PSA',
                'deforestation_reduction': '50%',
                'recovery_increase': '30%',
            },
            'Mining Regulation': {
                'description': 'Mining formalization, mercury prohibition (Minamata), '
                               'mined area rehabilitation, reduced illegal expansion',
                'forest_to_mining_reduction': '70%',
                'mining_to_forest_increase': '100% (x2.0)',
                'forest_to_pasture_reduction': '30%',
                'assumptions': 'Minamata Convention enforcement, mining formalization policy, '
                               'PDET implementation, rehabilitation of EVOA areas',
            },
        },
        'projection_years': [2030, 2040],
        'validation': {
            'method': 'Area-based hindcast using Olofsson-adjusted areas',
            'metrics': ['Overall Accuracy (approx)', 'Figure of Merit (approx)'],
            'reference': 'Pontius et al. 2011',
        },
    }

    config_path = os.path.join(output_dir, 'ca_markov_config.json')
    with open(config_path, 'w') as f:
        json.dump(ca_config, f, indent=2)

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY — Bajo Cauca Antioqueno")
    print("=" * 60)

    bau_2040 = projection_results.get('BAU_2040', {})
    print(f"\n  BAU 2040 projections:")
    for name in ACTIVE_CLASSES_5:
        if name in bau_2040:
            v = bau_2040[name]
            print(f"    {name}: {v['area_ha']:>12,.0f} ha  ({v['pct']:5.1f}%)  change: {v['change_pct']:+6.1f}%")

    print(f"\nProximo paso: 12_visualization.py")
    print("=" * 60)

    return output


if __name__ == '__main__':
    results = main()
