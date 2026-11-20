from datetime import date
from PyQt6.QtGui import QColor

class Alerte:
    SEUIL_ORANGE = 0.75
    SEUIL_ROUGE = 0.90

    COULEURS_TACHE = {
        "rouge": (QColor("#FFCDD2"), QColor("#B71C1C")),
        "orange": (QColor("#FFE0B2"), QColor("#E65100")),
    }

    COULEUR_ARBORESCENCE = {
        "rouge": QColor("#B71C1C"),
        "orange": QColor("#E65100"),
    }

    COULEUR_CERCLE = {
        "rouge": "#E53935",
        "orange": "#FB8C00",
    }

    @classmethod
    def niveau_ratio(cls, ratio):
        if ratio is None:
            return None
        if ratio >= cls.SEUIL_ROUGE:
            return "rouge"
        if ratio >= cls.SEUIL_ORANGE:
            return "orange"
        return None

    @classmethod
    def niveau_heures(cls, heures_prevues, heures_reelles):
        if not heures_prevues or heures_prevues <= 0:
            return None
        ratio = float(heures_reelles or 0) / float(heures_prevues)
        return cls.niveau_ratio(ratio)

    @classmethod
    def niveau_temps(cls, date_debut, date_fin):
        if not date_debut or not date_fin:
            return None
        aujourd_hui = date.today()
        if aujourd_hui <= date_debut:
            return None
        if aujourd_hui >= date_fin:
            return "rouge"
        total_jours = (date_fin - date_debut).days
        if total_jours <= 0:
            return None
        jours_ecoules = (aujourd_hui - date_debut).days
        return cls.niveau_ratio(jours_ecoules / total_jours)

    @classmethod
    def niveau_global(cls, niv_heures, niv_temps):
        if "rouge" in (niv_heures, niv_temps):
            return "rouge"
        if "orange" in (niv_heures, niv_temps):
            return "orange"
        return None

    @classmethod
    def evaluer_tache(cls, statut, heures_prevues, heures_reelles, date_debut, date_fin):
        """Retourne (niv_heures, niv_temps, niv_global), tous à None si TERMINEE."""
        if statut == "TERMINEE":
            return None, None, None
        niv_h = cls.niveau_heures(heures_prevues, heures_reelles)
        niv_t = cls.niveau_temps(date_debut, date_fin)
        return niv_h, niv_t, cls.niveau_global(niv_h, niv_t)