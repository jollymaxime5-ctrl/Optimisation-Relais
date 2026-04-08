import numpy as np


def profile_from_mysprint(v_max, f0_kg, v0, p_max_kg, drf, rf_peak):
    """
    Construit le profil cinématique depuis les variables My Sprint.
    Modèle mono-exponentiel — Samozino (2016).
    tau = Vmax / F0
    """
    tau   = v_max / f0_kg
    t_arr = np.arange(0, 12, 0.01)
    v_arr = v_max * (1 - np.exp(-t_arr / tau))
    x_arr = v_max * (t_arr - tau * (1 - np.exp(-t_arr / tau)))
    idx_95 = np.where(v_arr >= 0.95 * v_max)[0]
    t_acc  = float(t_arr[idx_95[0]]) if len(idx_95) > 0 else 12.0

    return {
        'v_max':    round(v_max, 2),
        'tau':      round(tau, 3),
        't_acc':    round(t_acc, 2),
        'a_max':    round(f0_kg, 2),
        'f0_kg':    round(f0_kg, 2),
        'v0':       round(v0, 2),
        'p_max_kg': round(p_max_kg, 2),
        'drf':      round(drf, 2),
        'rf_peak':  round(rf_peak, 2),
        't':        t_arr.tolist(),
        'v':        v_arr.tolist(),
        'x':        x_arr.tolist(),
        'methode':  'mysprint',
    }


def v_at_t(t, v_max, tau):
    """Vitesse à l'instant t — modèle exponentiel."""
    return v_max * (1 - np.exp(-t / tau))


def x_at_t(t, v_max, tau):
    """Position à l'instant t — modèle exponentiel."""
    return v_max * (t - tau * (1 - np.exp(-t / tau)))


def profile_from_splits(t_10m, t_20m, t_30m, masse=75):
    """
    Estime le profil depuis 3 temps intermédiaires (chrono manuel).
    Ajustement du modèle exponentiel sur les vitesses moyennes.

    ⚠️ Sur 30m, l'athlète n'atteint pas encore Vmax.
       Estimation corrigée avec facteur 0.88.
    """
    from scipy.optimize import curve_fit

    v_0_10  = 10 / t_10m
    v_10_20 = 10 / (t_20m - t_10m)
    v_20_30 = 10 / (t_30m - t_20m)

    t_mid_1 = t_10m / 2
    t_mid_2 = t_10m + (t_20m - t_10m) / 2
    t_mid_3 = t_20m + (t_30m - t_20m) / 2

    t_data = np.array([t_mid_1, t_mid_2, t_mid_3])
    v_data = np.array([v_0_10, v_10_20, v_20_30])

    def modele(t, v_max, tau):
        return v_max * (1 - np.exp(-t / tau))

    try:
        params, _ = curve_fit(
            modele, t_data, v_data,
            p0=[v_20_30 * 1.1, 1.5],
            bounds=([0, 0.1], [20, 10])
        )
        v_max_est, tau_est = params
    except Exception:
        v_max_est = v_20_30 * 1.05
        tau_est   = v_max_est / (v_0_10 / t_mid_1 * 2)

    # Correction : sur 30m l'athlète n'a pas encore atteint Vmax
    v_max_est = v_max_est * 0.88
    tau_est   = tau_est   * 0.85

    t_arr = np.arange(0, 12, 0.01)
    v_arr = v_max_est * (1 - np.exp(-t_arr / tau_est))
    x_arr = v_max_est * (t_arr - tau_est * (1 - np.exp(-t_arr / tau_est)))
    idx_95 = np.where(v_arr >= 0.95 * v_max_est)[0]
    t_acc  = float(t_arr[idx_95[0]]) if len(idx_95) > 0 else 12.0

    return {
        'v_max':    round(float(v_max_est), 2),
        'tau':      round(float(tau_est), 3),
        't_acc':    round(t_acc, 2),
        'a_max':    round(float(v_max_est / tau_est), 2),
        'f0_kg':    round(float(v_max_est / tau_est), 2),
        'v0':       round(float(v_max_est * 1.2), 2),
        'p_max_kg': round(float(v_max_est * v_max_est / tau_est / 4), 2),
        'drf':      0.0,
        'rf_peak':  0.0,
        't':        t_arr.tolist(),
        'v':        v_arr.tolist(),
        'x':        x_arr.tolist(),
        'methode':  'chrono_manuel',
        'precision': 'estimation — à confirmer avec My Sprint',
    }


def profile_from_100m(t_100m):
    """
    Estime le profil depuis le temps au 100m uniquement.
    ⚠️ Estimation approximative — précision ±15%
    """
    v_max_est = 100 / t_100m * 1.18
    tau_est   = 0.88 + (t_100m - 10.0) * 0.15
    tau_est   = max(0.5, min(tau_est, 2.5))

    t_arr = np.arange(0, 12, 0.01)
    v_arr = v_max_est * (1 - np.exp(-t_arr / tau_est))
    x_arr = v_max_est * (t_arr - tau_est * (1 - np.exp(-t_arr / tau_est)))
    idx_95 = np.where(v_arr >= 0.95 * v_max_est)[0]
    t_acc  = float(t_arr[idx_95[0]]) if len(idx_95) > 0 else 12.0

    return {
        'v_max':    round(v_max_est, 2),
        'tau':      round(tau_est, 3),
        't_acc':    round(t_acc, 2),
        'a_max':    round(v_max_est / tau_est, 2),
        'f0_kg':    round(v_max_est / tau_est, 2),
        'v0':       round(v_max_est * 1.2, 2),
        'p_max_kg': round(v_max_est * v_max_est / tau_est / 4, 2),
        'drf':      0.0,
        'rf_peak':  0.0,
        't':        t_arr.tolist(),
        'v':        v_arr.tolist(),
        'x':        x_arr.tolist(),
        'methode':  '100m',
        'precision': 'estimation ±15% — à confirmer avec My Sprint',
    }
def profile_from_60m(t_60m):
    """
    Estime le profil depuis le temps au 60m.
    Meilleure précision que le 100m car moins de fatigue.

    ⚠️ Estimation approximative — précision ±10%

    Paramètre :
        t_60m : temps au 60m en secondes (hors temps de réaction)
    """
    # Sur 60m l'athlète atteint ~92-95% de Vmax
    # Facteur empirique calibré sur données universitaires
    v_max_est = 60 / t_60m * 1.08

    # tau : relation empirique depuis données sprinters universitaires
    tau_est = 0.75 + (t_60m - 7.0) * 0.12
    tau_est = max(0.5, min(tau_est, 2.0))  # bornes physiques

    t_arr = np.arange(0, 12, 0.01)
    v_arr = v_max_est * (1 - np.exp(-t_arr / tau_est))
    x_arr = v_max_est * (t_arr - tau_est * (1 - np.exp(-t_arr / tau_est)))
    idx_95 = np.where(v_arr >= 0.95 * v_max_est)[0]
    t_acc  = float(t_arr[idx_95[0]]) if len(idx_95) > 0 else 12.0

    return {
        'v_max':    round(v_max_est, 2),
        'tau':      round(tau_est, 3),
        't_acc':    round(t_acc, 2),
        'a_max':    round(v_max_est / tau_est, 2),
        'f0_kg':    round(v_max_est / tau_est, 2),
        'v0':       round(v_max_est * 1.2, 2),
        'p_max_kg': round(v_max_est * v_max_est / tau_est / 4, 2),
        'drf':      0.0,
        'rf_peak':  0.0,
        't':        t_arr.tolist(),
        'v':        v_arr.tolist(),
        'x':        x_arr.tolist(),
        'methode':  '60m',
        'precision': 'estimation ±10% — à confirmer avec My Sprint',
    }

def profile_from_kinovea(filepath):
    """
    Estime le profil depuis un fichier CSV exporté par Kinovea.
    Ajustement du modèle exponentiel sur x(t).
    """
    import pandas as pd
    from scipy.optimize import curve_fit

    try:
        df = pd.read_csv(filepath, sep=';', decimal=',')
    except Exception:
        df = pd.read_csv(filepath, sep=',', decimal='.')

    df.columns = [c.strip().lower() for c in df.columns]
    col_t = [c for c in df.columns if 'time' in c or 'temps' in c][0]
    col_x = [c for c in df.columns if c == 'x' or 'pos' in c][0]

    t_data = df[col_t].values.astype(float)
    x_data = df[col_x].values.astype(float)
    t_data = t_data - t_data[0]
    x_data = np.abs(x_data - x_data[0])

    def modele_x(t, v_max, tau):
        return v_max * (t - tau * (1 - np.exp(-t / tau)))

    try:
        params, _ = curve_fit(
            modele_x, t_data, x_data,
            p0=[8.0, 1.2],
            bounds=([0, 0.1], [20, 10])
        )
        v_max_est, tau_est = params
    except Exception as e:
        raise ValueError(f"Impossible d'ajuster le modèle Kinovea : {e}")

    t_arr = np.arange(0, 12, 0.01)
    v_arr = v_max_est * (1 - np.exp(-t_arr / tau_est))
    x_arr = v_max_est * (t_arr - tau_est * (1 - np.exp(-t_arr / tau_est)))
    idx_95 = np.where(v_arr >= 0.95 * v_max_est)[0]
    t_acc  = float(t_arr[idx_95[0]]) if len(idx_95) > 0 else 12.0

    return {
        'v_max':    round(float(v_max_est), 2),
        'tau':      round(float(tau_est), 3),
        't_acc':    round(t_acc, 2),
        'a_max':    round(float(v_max_est / tau_est), 2),
        'f0_kg':    round(float(v_max_est / tau_est), 2),
        'v0':       round(float(v_max_est * 1.2), 2),
        'p_max_kg': round(float(v_max_est * v_max_est / tau_est / 4), 2),
        'drf':      0.0,
        'rf_peak':  0.0,
        't':        t_arr.tolist(),
        'v':        v_arr.tolist(),
        'x':        x_arr.tolist(),
        'methode':  'kinovea',
    }


def profile_from_movella(filepath):
    """
    Estime le profil depuis un fichier CSV Movella DOT.
    ⚠️ Placement recommandé : sternum ou cuisse.
    """
    import sys, os
    sys.path.append(os.path.dirname(__file__))
    from kinematics import process_session
    from scipy.optimize import curve_fit

    result   = process_session(filepath)
    v_arr_np = np.array(result['velocity'])
    t_arr_np = np.array(result['t'])

    idx_vmax    = np.argmax(v_arr_np)
    t_acc_phase = t_arr_np[:idx_vmax + 1]
    v_acc_phase = v_arr_np[:idx_vmax + 1]

    def modele_v(t, v_max, tau):
        return v_max * (1 - np.exp(-t / tau))

    try:
        params, _ = curve_fit(
            modele_v, t_acc_phase, v_acc_phase,
            p0=[result['v_max'], 1.2],
            bounds=([0, 0.1], [20, 10])
        )
        v_max_est, tau_est = params
    except Exception:
        v_max_est = result['v_max']
        tau_est   = 1.2

    t_out = np.arange(0, 12, 0.01)
    v_out = v_max_est * (1 - np.exp(-t_out / tau_est))
    x_out = v_max_est * (t_out - tau_est * (1 - np.exp(-t_out / tau_est)))
    idx_95 = np.where(v_out >= 0.95 * v_max_est)[0]
    t_acc  = float(t_out[idx_95[0]]) if len(idx_95) > 0 else 12.0

    return {
        'v_max':    round(float(v_max_est), 2),
        'tau':      round(float(tau_est), 3),
        't_acc':    round(t_acc, 2),
        'a_max':    round(float(v_max_est / tau_est), 2),
        'f0_kg':    round(float(v_max_est / tau_est), 2),
        'v0':       round(float(v_max_est * 1.2), 2),
        'p_max_kg': round(float(v_max_est * v_max_est / tau_est / 4), 2),
        'drf':      0.0,
        'rf_peak':  0.0,
        't':        t_out.tolist(),
        'v':        v_out.tolist(),
        'x':        x_out.tolist(),
        'methode':  'movella_imu',
        'precision': 'sternum/cuisse recommandé',
    }


if __name__ == '__main__':

    pm = profile_from_mysprint(8.92, 4.2, 11.5, 19.0, 8.5, 0.42)
    pn = profile_from_mysprint(8.50, 4.0, 11.0, 18.0, 8.5, 0.40)

    print("=== Profil Maxime ===")
    print(f"  V_max : {pm['v_max']} m/s")
    print(f"  tau   : {pm['tau']} s")
    print(f"  t_acc : {pm['t_acc']} s")

    tau_m = pm['tau']
    v_tau = v_at_t(tau_m, pm['v_max'], tau_m)
    print(f"\nVérification : à t=tau ({tau_m:.2f}s), v = {v_tau:.2f} m/s")
    print(f"  soit {v_tau/pm['v_max']*100:.1f}% de Vmax — doit être 63%")

    print("\n=== Test méthode B — chrono manuel ===")
    pc = profile_from_splits(t_10m=2.30, t_20m=3.70, t_30m=4.80)
    print(f"  V_max : {pc['v_max']} m/s")
    print(f"  tau   : {pc['tau']} s")
    print(f"  t_acc : {pc['t_acc']} s")

    print("\n=== Test méthode C — temps 100m ===")
    p100 = profile_from_100m(t_100m=11.2)
    print(f"  V_max : {p100['v_max']} m/s")
    print(f"  tau   : {p100['tau']} s")
    print(f"  t_acc : {p100['t_acc']} s")
    print(f"  Note  : {p100['precision']}")
    print("\n=== Test méthode — temps 60m ===")
    # Maxime : si tu cours le 60m en ~7.3s par exemple
    p60 = profile_from_60m(t_60m=7.3)
    print(f"  V_max : {p60['v_max']} m/s")
    print(f"  tau   : {p60['tau']} s")
    print(f"  t_acc : {p60['t_acc']} s")
    print(f"  Note  : {p60['precision']}")