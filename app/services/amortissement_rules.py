"""Règles métier amortissement : suivi journalier, prorata et exercices dus."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal


def _to_date(value: date | datetime | str | None) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def diff_days(start: date, end: date) -> int:
    return max(0, (end - start).days)


def round_money(value: float | Decimal) -> Decimal:
    return Decimal(str(round(float(value), 2)))


def compute_daily_tracking(
    valeur_achat: float | Decimal,
    duree_vie: int,
    date_acquisition: date | str,
    reference: date | None = None,
) -> dict | None:
    va = float(valeur_achat or 0)
    dv = int(duree_vie or 0)
    acq = _to_date(date_acquisition)
    today = reference or date.today()

    if not acq or va <= 0 or dv <= 0:
        return None

    dotation_annuelle = va / dv
    journalier = dotation_annuelle / 365
    jours = diff_days(acq, today)
    amort_courant = min(journalier * jours, va)
    vnc = max(va - amort_courant, 0)
    progression = min(100.0, (amort_courant / va) * 100) if va > 0 else 0.0

    return {
        "dotation_annuelle": dotation_annuelle,
        "amortissement_journalier": journalier,
        "jours_ecoules": jours,
        "amortissement_courant": amort_courant,
        "vnc_actuelle": vnc,
        "progression": progression,
        "statut": amortissement_status(progression),
    }


def amortissement_status(progression: float) -> str:
    if progression <= 0:
        return "Non amorti"
    if progression < 50:
        return "En cours d'amortissement"
    if progression < 100:
        return "Semi-amorti"
    return "Totalement amorti"


def compute_prorata_dotation(
    date_acquisition: date | str,
    exercice: int,
    dotation_annuelle: float,
) -> float:
    acq = _to_date(date_acquisition)
    if not acq:
        return dotation_annuelle
    if acq.year == int(exercice):
        end = date(int(exercice), 12, 31)
        days = diff_days(acq, end) + 1
        return dotation_annuelle * (days / 365)
    return dotation_annuelle


def get_due_exercise_info(
    date_acquisition: date | str,
    amortissements_for_immo: list,
    reference: date | None = None,
    *,
    valeur_achat: float | None = None,
    duree_vie: int | None = None,
) -> dict:
    today = reference or date.today()
    acq = _to_date(date_acquisition)
    if not acq:
        return {"due": False, "due_exercice": None}

    if not amortissements_for_immo:
        last_event = acq
        last_exercice = acq.year - 1
        latest = None
    else:
        latest = max(amortissements_for_immo, key=lambda a: int(a.exercice))
        last_event = _to_date(latest.date_calcul) or acq
        last_exercice = int(latest.exercice)

    days_since = diff_days(last_event, today)
    due_exercice = last_exercice + 1

    if any(int(a.exercice) == due_exercice for a in amortissements_for_immo):
        return {"due": False, "due_exercice": None, "days_since": days_since}

    va = float(valeur_achat or 0)
    dv = int(duree_vie or 0)
    last_possible = acq.year + dv - 1 if dv > 0 else acq.year

    officially_full = latest and (
        float(latest.valeur_nette) <= 0
        or (va > 0 and float(latest.cumul) >= va)
    )

    tracking = None
    if va > 0 and dv > 0:
        tracking = compute_daily_tracking(va, dv, acq, today)

    if tracking and not officially_full:
        if tracking["progression"] >= 100 or tracking["vnc_actuelle"] <= 0:
            return {"due": True, "due_exercice": due_exercice, "days_since": days_since}

    if days_since >= 365:
        return {"due": True, "due_exercice": due_exercice, "days_since": days_since}

    if due_exercice <= last_possible and today.year >= due_exercice and due_exercice == last_possible:
        return {"due": True, "due_exercice": due_exercice, "days_since": days_since}

    return {"due": False, "due_exercice": None, "days_since": days_since}


def finalize_amounts(
    valeur_achat: float,
    cumul_precedent: float,
    montant_exercice: float,
) -> tuple[Decimal, Decimal, Decimal]:
    va = float(valeur_achat)
    cp = float(cumul_precedent or 0)
    reste = max(va - cp, 0)
    dotation = min(float(montant_exercice), reste)
    if dotation < 0:
        dotation = 0
    cumul = cp + dotation
    if cumul > va:
        cumul = va
        dotation = va - cp
    vnc = max(va - cumul, 0)
    return round_money(dotation), round_money(cumul), round_money(vnc)


def compute_official_lineaire(
    immobilisation,
    exercice: int,
    cumul_precedent: float = 0,
) -> dict:
    va = float(immobilisation.valeur_achat)
    dv = int(immobilisation.duree_vie)
    if dv <= 0:
        return {
            "montant_annuel": Decimal("0"),
            "cumul": round_money(cumul_precedent),
            "valeur_nette": round_money(va),
            "taux": Decimal("0"),
        }
    taux = round_money(100 / dv)
    dotation_annuelle = va / dv
    acq = _to_date(immobilisation.date_acquisition)
    brut = compute_prorata_dotation(acq, exercice, dotation_annuelle)
    montant, cumul, vnc = finalize_amounts(va, cumul_precedent, brut)
    return {
        "montant_annuel": montant,
        "cumul": cumul,
        "valeur_nette": vnc,
        "taux": taux,
    }
