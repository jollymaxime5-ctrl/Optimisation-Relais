import streamlit as st
from athlete_db import save_athlete, load_athlete, list_athletes, delete_athlete
from relay_optimizer import compute_mark
from mysprint_parser import (
    profile_from_mysprint,
    profile_from_splits,
    profile_from_100m,
    profile_from_60m,
    profile_from_kinovea,
)

st.set_page_config(
    page_title="Optimisation Relais",
    page_icon="🏃",
    layout="centered",
)

st.title("Optimisation Relais")
st.caption("Optimisation de la zone de transmission — 4x100m")

page = st.sidebar.selectbox(
    "Navigation",
    ["Calculer une marque", "Gérer les athlètes"]
)

# ─────────────────────────────────────────────
# PAGE 1 — CALCULER UNE MARQUE
# ─────────────────────────────────────────────

if page == "Calculer une marque":

    st.header("Calcul de la marque optimale")
    athletes = list_athletes()

    if len(athletes) < 2:
        st.warning("Il faut au moins 2 athlètes en base. Va dans 'Gérer les athlètes'.")

    else:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Donneur")
            donneur = st.selectbox("Choisir le donneur", athletes, key="donneur")
        with col2:
            st.subheader("Receveur")
            receveur = st.selectbox("Choisir le receveur", athletes, key="receveur")

        couloir    = st.selectbox("Couloir", [1, 2, 3, 4, 5, 6, 7, 8])
        t_reaction = st.slider(
            "Temps de réaction du receveur (s)",
            min_value=0.10, max_value=0.35, value=0.18, step=0.01,
        )

        if st.button("Calculer la marque"):
            if donneur == receveur:
                st.error("Le donneur et le receveur doivent être différents.")
            else:
                profil_donneur  = load_athlete(donneur)
                profil_receveur = load_athlete(receveur)
                with st.spinner("Calcul en cours..."):
                    resultat = compute_mark(
                        profil_donneur  = profil_donneur,
                        profil_receveur = profil_receveur,
                        couloir         = couloir,
                        t_reaction      = t_reaction,
                    )

                if resultat['marque'] is None:
                    st.error("Aucune transmission trouvée.")
                else:
                    st.success("Calcul terminé !")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Marque au sol",
                                  f"{resultat['marque_avec_couloir']} m",
                                  help="Distance à mesurer avant le début de la zone")
                    with col2:
                        st.metric("Transmission à",
                                  f"{resultat['position_transmission']} m",
                                  help="Position dans la zone")
                    with col3:
                        st.metric("Vitesse au passage",
                                  f"{resultat['vitesse_passage']} m/s")

                    st.info(
                        f"Couloir {couloir} → correction +{resultat['correction_couloir']} m  |  "
                        f"Écart de vitesse : {resultat['ecart_vitesse']} m/s  |  "
                        f"{resultat['qualite']}"
                    )

# ─────────────────────────────────────────────
# PAGE 2 — GÉRER LES ATHLÈTES
# ─────────────────────────────────────────────

elif page == "Gérer les athlètes":

    st.header("Gestion des athlètes")

    # Initialiser la mémoire de session
    if 'profil_calcule' not in st.session_state:
        st.session_state.profil_calcule = None

    # Athlètes existants
    athletes = list_athletes()
    if athletes:
        st.subheader("Athlètes enregistrés")
        for nom_a in athletes:
            profil = load_athlete(nom_a)
            with st.expander(f"{nom_a} — {profil.get('methode', 'my sprint')}"):
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("V_max", f"{profil['v_max']} m/s")
                col2.metric("tau",   f"{profil['tau']} s")
                col3.metric("t_acc", f"{profil['t_acc']} s")
                col4.metric("a_max", f"{profil['a_max']} m/s²")
                if profil.get('precision'):
                    st.caption(f"⚠️ {profil['precision']}")
                if st.button(f"Supprimer {nom_a}", key=f"del_{nom_a}"):
                    delete_athlete(nom_a)
                    st.rerun()
    else:
        st.info("Aucun athlète enregistré pour l'instant.")

    st.divider()

    # Formulaire d'ajout
    st.subheader("Ajouter un athlète")
    nom = st.text_input("Nom de l'athlète")

    methode = st.selectbox(
        "Méthode de mesure",
        [
            "My Sprint",
            "Chrono manuel (10m / 20m / 30m)",
            "Temps au 60m",
            "Temps au 100m",
            "Kinovea (fichier CSV)",
        ]
    )

    # ── My Sprint ──
    if methode == "My Sprint":
        st.caption("Entre les valeurs issues de My Sprint")
        col1, col2 = st.columns(2)
        with col1:
            v_max    = st.number_input("V_max (m/s)",  value=9.0,  step=0.1)
            f0_kg    = st.number_input("F(0) (N/kg)",  value=8.0,  step=0.1)
            v0       = st.number_input("V(0) (m/s)",   value=11.5, step=0.1)
        with col2:
            p_max_kg = st.number_input("P_max (W/kg)", value=19.0, step=0.1)
            drf      = st.number_input("DRF (%)",      value=8.5,  step=0.1)
            rf_peak  = st.number_input("RF_peak",      value=0.42, step=0.01)
        if st.button("Calculer le profil", key="btn_ms"):
            st.session_state.profil_calcule = profile_from_mysprint(
                v_max=v_max, f0_kg=f0_kg, v0=v0,
                p_max_kg=p_max_kg, drf=drf, rf_peak=rf_peak,
            )

    # ── Chrono manuel ──
    elif methode == "Chrono manuel (10m / 20m / 30m)":
        st.caption("Entre les temps chronométrés depuis le départ arrêté")
        col1, col2, col3 = st.columns(3)
        with col1:
            t_10m = st.number_input("Temps 10m (s)", value=2.30, step=0.01)
        with col2:
            t_20m = st.number_input("Temps 20m (s)", value=3.70, step=0.01)
        with col3:
            t_30m = st.number_input("Temps 30m (s)", value=4.80, step=0.01)
        if st.button("Calculer le profil", key="btn_chrono"):
            if t_20m <= t_10m or t_30m <= t_20m:
                st.error("Les temps doivent être croissants.")
            else:
                st.session_state.profil_calcule = profile_from_splits(t_10m, t_20m, t_30m)

    # ── 60m ──
    elif methode == "Temps au 60m":
        st.caption("Temps au 60m depuis le départ arrêté")
        t_60m = st.number_input("Temps 60m (s)", value=7.5, step=0.01)
        if st.button("Calculer le profil", key="btn_60"):
            st.session_state.profil_calcule = profile_from_60m(t_60m)

    # ── 100m ──
    elif methode == "Temps au 100m":
        st.caption("⚠️ Estimation large (±15%) — utiliser uniquement sans autre donnée")
        t_100m = st.number_input("Temps 100m (s)", value=11.5, step=0.01)
        if st.button("Calculer le profil", key="btn_100"):
            st.session_state.profil_calcule = profile_from_100m(t_100m)

    # ── Kinovea ──
    elif methode == "Kinovea (fichier CSV)":
        st.caption("Importe le fichier CSV exporté par Kinovea")
        fichier = st.file_uploader("Fichier CSV Kinovea", type=["csv"])
        if fichier and st.button("Calculer le profil", key="btn_kino"):
            import tempfile, os
            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
                tmp.write(fichier.read())
                tmp_path = tmp.name
            try:
                st.session_state.profil_calcule = profile_from_kinovea(tmp_path)
            except Exception as e:
                st.error(f"Erreur lecture Kinovea : {e}")
            finally:
                os.unlink(tmp_path)

    # ── Affichage du profil calculé + sauvegarde ──
    if st.session_state.profil_calcule is not None:

        st.divider()
        st.subheader("Profil calculé")

        p = st.session_state.profil_calcule
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("V_max", f"{p['v_max']} m/s")
        col2.metric("tau",   f"{p['tau']} s")
        col3.metric("t_acc", f"{p['t_acc']} s")
        col4.metric("a_max", f"{p['a_max']} m/s²")

        if p.get('precision'):
            st.caption(f"⚠️ {p['precision']}")

        if not nom:
            st.warning("Entre un nom pour sauvegarder l'athlète.")
        else:
            if st.button("Enregistrer l'athlète"):
                save_athlete(nom, p)
                st.session_state.profil_calcule = None
                st.success(f"Athlète '{nom}' enregistré !")
                st.rerun()