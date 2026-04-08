import numpy as np
from mysprint_parser import profile_from_mysprint, v_at_t, x_at_t

LANE_CORRECTIONS = {
    1: 0.00,
    2: 0.30,
    3: 0.62,
    4: 0.93,
    5: 1.25,
    6: 1.56,
    7: 1.88,
    8: 2.16,
}


def compute_mark(profil_donneur, profil_receveur,
                 couloir=1, t_reaction=0.18):
    """
    Calcule la position optimale de la marque au sol.
    Modèle mono-exponentiel — Samozino (2016).
    Le donneur est à vitesse constante dans la zone.
    """

    ZONE = 30.0
    dt   = 0.01

    vd_max = profil_donneur['v_max']
    tau_d  = profil_donneur['tau']
    vr_max = profil_receveur['v_max']
    tau_r  = profil_receveur['tau']

    # Vitesse d'entrée en zone depuis le profil exponentiel
    t_test = np.arange(0, 20, 0.001)
    x_test = x_at_t(t_test, vd_max, tau_d)
    idx_90 = np.where(x_test >= 90)[0]
    v_entree = v_at_t(t_test[idx_90[0]], vd_max, tau_d) if len(idx_90) > 0 else vd_max * 0.95

    meilleure_marque = None
    meilleur_score   = float('inf')
    meilleure_pos    = None
    meilleure_vpass  = None
    meilleur_ecart   = float('inf')

    for d_marque in np.arange(0.0, 40.0, 0.05):

        t_avant_zone  = d_marque / v_entree
        t_depart_r    = t_reaction - t_avant_zone

        min_ecart_pos = float('inf')
        pos_local     = None
        vpass_local   = None
        ecart_v_local = float('inf')

        for t in np.arange(0.0, 8.0, dt):

            xd = v_entree * t
            vd = v_entree

            if xd > ZONE:
                break

            t_r = t - t_depart_r
            if t_r < 0:
                continue

            xr = x_at_t(t_r, vr_max, tau_r)
            vr = v_at_t(t_r, vr_max, tau_r)

            ecart_pos = abs(xd - xr)
            if ecart_pos < min_ecart_pos:
                min_ecart_pos = ecart_pos
                pos_local     = round(xd, 2)
                vpass_local   = round((vd + vr) / 2, 2)
                ecart_v_local = abs(vd - vr)

        if pos_local is not None and min_ecart_pos < 2.0:
            score = ecart_v_local + abs(pos_local - 20.0) * 0.08
            if score < meilleur_score:
                meilleur_score   = score
                meilleure_marque = d_marque
                meilleure_pos    = pos_local
                meilleure_vpass  = vpass_local
                meilleur_ecart   = ecart_v_local

    correction    = LANE_CORRECTIONS.get(couloir, 0.0)
    marque_finale = round(meilleure_marque + correction, 2) if meilleure_marque is not None else None

    if meilleure_pos is not None:
        if meilleure_pos < 10:
            qualite = "début de zone — risque de sortie"
        elif meilleure_pos < 20:
            qualite = "milieu de zone — optimal"
        else:
            qualite = "fin de zone — acceptable mais limite"
    else:
        qualite = "aucune transmission trouvée"

    return {
        'marque':                round(meilleure_marque, 2) if meilleure_marque else None,
        'marque_avec_couloir':   marque_finale,
        'correction_couloir':    correction,
        'position_transmission': meilleure_pos,
        'vitesse_passage':       meilleure_vpass,
        'ecart_vitesse':         round(meilleur_ecart, 2),
        'qualite':               qualite,
        'v_entree_donneur':      round(v_entree, 2),
        'couloir':               couloir,
        't_reaction':            t_reaction,
    }


if __name__ == '__main__':

    pm = profile_from_mysprint(8.92, 7.53, 11.5, 19.0, 8.5, 0.42)
    pn = profile_from_mysprint(8.50, 6.36, 11.0, 18.0, 8.5, 0.40)

    print("=== Maxime donne à Nolan — couloir 4 ===")
    r = compute_mark(pm, pn, couloir=4, t_reaction=0.18)

    if r['marque'] is not None:
        print(f"  Vitesse entrée zone   : {r['v_entree_donneur']} m/s")
        print(f"  Marque brute          : {r['marque']} m avant la zone")
        print(f"  Correction couloir {r['couloir']}  : +{r['correction_couloir']} m")
        print(f"  Marque finale         : {r['marque_avec_couloir']} m avant la zone")
        print(f"  Transmission à        : {r['position_transmission']} m dans la zone")
        print(f"  Vitesse au passage    : {r['vitesse_passage']} m/s")
        print(f"  Écart de vitesse      : {r['ecart_vitesse']} m/s")
        print(f"  Qualité               : {r['qualite']}")
    else:
        print("  Aucune transmission trouvée.")