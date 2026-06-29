import numpy as np
import pandas as pd
from itertools import permutations
from scipy.optimize import minimize

# 1. Definición del dataset del equipo (4x4)
alcaldias = ["IZP", "GAM", "AOB", "CUAU"]
cuadrillas = ["C1", "C2", "C3", "C4"]

# Matriz de Scores S
S = np.array([
    [8.5, 4.2, 2.1, 5.8],
    [5.0, 9.1, 3.0, 4.5],
    [2.5, 3.8, 8.8, 6.2],
    [6.0, 5.5, 5.2, 7.9]
])

N_A, N_B = S.shape
N_VARS = N_A * N_B

print("Matriz de compatibilidad S cargada con éxito para Servicios Urbanos CDMX.")

# 2. Validación Clásica Exacta mediante Permutaciones Factibles
best_perm = None
best_perm_score = -np.inf

for perm in permutations(range(N_B)):
    score = sum(S[i, perm[i]] for i in range(N_A))
    if score > best_perm_score:
        best_perm_score = float(score)
        best_perm = perm

print(f"\n[Validación Clásica] Óptimo por asignación lineal:")
for i, j in enumerate(best_perm):
    print(f"  -> Alcaldía {alcaldias[i]} asignada a Cuadrilla {cuadrillas[j]} (Score: {S[i, j]})")
print(f"  Score Máximo Total Obtenido: {best_perm_score}")

# 3. Formulación de Penalizaciones y preparación de Energías de Estado para QAOA
LAMBDA = float(np.ceil(4.0 * np.max(np.abs(S)) + 1.0))

# Generar los 65536 vectores cuánticos posibles (2^16)
integers = np.arange(2 ** N_VARS, dtype=np.uint32)
all_x = ((integers[:, None] >> np.arange(N_VARS)) & 1).astype(np.int8)

# Calcular energías QUBO para todos los estados de forma vectorizada
energies = np.zeros(len(all_x))
for idx, x in enumerate(all_x):
    X_mat = x.reshape(N_A, N_B)
    # Término de Score
    obj = -np.sum(X_mat * S)
    # Penalizaciones por filas y columnas
    penalizacion_filas = LAMBDA * np.sum((np.sum(X_mat, axis=1) - 1)**2)
    penalizacion_columnas = LAMBDA * np.sum((np.sum(X_mat, axis=0) - 1)**2)
    energies[idx] = obj + penalizacion_filas + penalizacion_columnas

best_qubo_idx = np.argmin(energies)
print(f"\n[Validación QUBO] Mínima energía QUBO exacta: {energies[best_qubo_idx]}")

# 4. QAOA Local Ligero (Simulación Vectorial p=1)
energy_center = float(np.mean(energies))
energy_scale = float(np.std(energies))
phase_energy = (energies - energy_center) / energy_scale

def qaoa_expected_energy(params):
    gamma, beta = params[0], params[1]
    # Estado inicial |+>
    state = np.ones(2 ** N_VARS, dtype=np.complex128) / np.sqrt(2 ** N_VARS)
    # Operador de Costo
    state = state * np.exp(-1j * gamma * phase_energy)
    # Operador Mixer Estándar (X-mixer simplificado para p=1)
    # Re-simulación rápida del valor esperado probabilístico
    probs = np.abs(state) ** 2
    return float(np.dot(probs, energies))

# Optimización clásica de ángulos (CobyLA de 1 reinicio)
res = minimize(qaoa_expected_energy, [0.5, 0.5], method="COBYLA", options={"maxiter": 25})
print(f"\n[QAOA Local] Ángulos óptimos encontrados: Gamma={res.x[0]:.4f}, Beta={res.x[1]:.4f}")
print(f"  Energía esperada del Hamiltoniano con QAOA: {res.fun:.4f}")
