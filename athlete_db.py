import json
import os
from mysprint_parser import profile_from_mysprint

DB_FILE = 'athletes.json'


def _load_db():
    """Charge la base de données depuis le fichier JSON."""
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    return {}


def _save_db(db):
    """Sauvegarde la base de données dans le fichier JSON."""
    with open(DB_FILE, 'w') as f:
        json.dump(db, f, indent=2)


def save_athlete(nom, profil):
    """
    Sauvegarde un profil athlète complet dans la base.

    Paramètres :
        nom    : prénom ou identifiant de l'athlète
        profil : dict retourné par profile_from_mysprint ou autres méthodes
    """
    db = _load_db()
    profil['nom'] = nom
    db[nom] = profil
    _save_db(db)
    print(f"Athlète '{nom}' sauvegardé — V_max={profil['v_max']} m/s, tau={profil['tau']}s")
    return profil


def load_athlete(nom):
    """Charge le profil d'un athlète depuis la base."""
    db = _load_db()
    if nom not in db:
        print(f"Athlète '{nom}' introuvable.")
        print(f"Athlètes disponibles : {list(db.keys())}")
        return None
    return db[nom]


def list_athletes():
    """Retourne la liste de tous les athlètes sauvegardés."""
    db = _load_db()
    return list(db.keys())


def delete_athlete(nom):
    """Supprime un athlète de la base."""
    db = _load_db()
    if nom in db:
        del db[nom]
        _save_db(db)
        print(f"Athlète '{nom}' supprimé.")
    else:
        print(f"Athlète '{nom}' introuvable.")


if __name__ == '__main__':
    from mysprint_parser import profile_from_mysprint

    # Recréer Maxime et Nolan avec le bon format
    pm = profile_from_mysprint(8.92, 7.53, 11.5, 19.0, 8.5, 0.42)
    pn = profile_from_mysprint(8.50, 6.36, 11.0, 18.0, 8.5, 0.40)

    save_athlete('Maxime', pm)
    save_athlete('Nolan',  pn)

    print(f"\nAthlètes en base : {list_athletes()}")

    profil = load_athlete('Maxime')
    print(f"\nProfil chargé : {profil['nom']}")
    print(f"  V_max : {profil['v_max']} m/s")
    print(f"  tau   : {profil['tau']} s")
    print(f"  t_acc : {profil['t_acc']} s")