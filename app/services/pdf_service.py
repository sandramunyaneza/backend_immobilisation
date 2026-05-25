"""
Génération de PDF (ReportLab) pour les états de sortie ImmoManager.
Données issues de PostgreSQL — aucune donnée statique.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session, joinedload

from app.models.amortissement import Amortissement
from app.models.immobilisation import Immobilisation
from app.models.maintenance import Maintenance, Panne, Reparation
from app.models.stock import DemandePiece, MouvementStock, PieceRechange, StockPiece
from app.models.systeme import Decision, JournalActivite

APP_NAME = "ImmoManager"
FOOTER_TEXT = "ImmoManager — Document généré automatiquement"


def _money(value: Any) -> str:
    if value is None:
        return "—"
    try:
        n = float(value)
    except (TypeError, ValueError):
        return "—"
    return f"${n:,.2f}"


def _str(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, datetime):
        return value.strftime("%d/%m/%Y %H:%M")
    if isinstance(value, date):
        return value.strftime("%d/%m/%Y")
    return str(value)


def _pdf_response(buffer: BytesIO, filename: str) -> tuple[bytes, str]:
    buffer.seek(0)
    return buffer.getvalue(), filename


class PdfBuilder:
    """Construit un PDF avec en-tête ImmoManager, tableau et pied de page paginé."""

    def __init__(
        self,
        title: str,
        *,
        landscape_mode: bool = False,
        subtitle: str | None = None,
    ):
        self.title = title
        self.subtitle = subtitle
        self.pagesize = landscape(A4) if landscape_mode else A4
        self.buffer = BytesIO()
        self.story: list[Any] = []
        self._styles = getSampleStyleSheet()
        self._title_style = ParagraphStyle(
            "ImmoTitle",
            parent=self._styles["Heading1"],
            fontSize=16,
            spaceAfter=6,
            textColor=colors.HexColor("#0f172a"),
        )
        self._meta_style = ParagraphStyle(
            "ImmoMeta",
            parent=self._styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#64748b"),
        )

    def _header_block(self) -> None:
        self.story.append(Paragraph(APP_NAME, self._meta_style))
        self.story.append(Spacer(1, 0.15 * cm))
        self.story.append(Paragraph(self.title, self._title_style))
        if self.subtitle:
            self.story.append(Paragraph(self.subtitle, self._meta_style))
        gen = datetime.now().strftime("%d/%m/%Y à %H:%M")
        self.story.append(Paragraph(f"Date de génération : {gen}", self._meta_style))
        self.story.append(Spacer(1, 0.5 * cm))

    def add_empty_message(self) -> None:
        self._header_block()
        self.story.append(
            Paragraph(
                "Aucune donnée disponible pour cet état.",
                self._styles["Normal"],
            )
        )

    def add_table(self, headers: list[str], rows: list[list[str]]) -> None:
        self._header_block()
        if not rows:
            self.story.append(
                Paragraph(
                    "Aucune donnée disponible pour cet état.",
                    self._styles["Normal"],
                )
            )
            return

        data = [headers] + rows
        table = Table(data, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#e2e8f0")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        self.story.append(table)

    def _draw_footer(self, canvas, _doc) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748b"))
        page_num = canvas.getPageNumber()
        canvas.drawString(1.5 * cm, 1 * cm, FOOTER_TEXT)
        canvas.drawRightString(
            self.pagesize[0] - 1.5 * cm,
            1 * cm,
            f"Page {page_num}",
        )
        canvas.restoreState()

    def build(self) -> BytesIO:
        doc = SimpleDocTemplate(
            self.buffer,
            pagesize=self.pagesize,
            leftMargin=1.5 * cm,
            rightMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.8 * cm,
        )
        doc.build(
            self.story,
            onFirstPage=self._draw_footer,
            onLaterPages=self._draw_footer,
        )
        self.buffer.seek(0)
        return self.buffer


def _filename(prefix: str) -> str:
    return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"


# --- Collecte des données ---


def _immo_label(im: Immobilisation) -> str:
    return im.nom or f"#{im.id_immobilisation}"


def fetch_immobilisations_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(Immobilisation)
        .options(joinedload(Immobilisation.categorie))
        .order_by(Immobilisation.nom)
        .all()
    )
    headers = [
        "Code inventaire",
        "Nom",
        "Catégorie",
        "Date acquisition",
        "Valeur achat ($)",
        "Durée vie",
        "État",
        "Statut",
    ]
    rows = [
        [
            _str(im.code_inventaire),
            _str(im.nom),
            _str(im.categorie.nom_categorie if im.categorie else None),
            _str(im.date_acquisition),
            _money(im.valeur_achat),
            _str(im.duree_vie),
            _str(im.etat),
            _str(im.statut),
        ]
        for im in rows_db
    ]
    return headers, rows


def fetch_amortissements_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(Amortissement)
        .options(joinedload(Amortissement.immobilisation))
        .order_by(Amortissement.exercice.desc(), Amortissement.id_amortissement.desc())
        .all()
    )
    headers = [
        "Immobilisation",
        "Exercice",
        "Méthode",
        "Taux (%)",
        "Dotation ($)",
        "Cumul ($)",
        "VNC ($)",
        "Date calcul",
    ]
    rows = [
        [
            _str(a.immobilisation.nom if a.immobilisation else a.id_immobilisation),
            _str(a.exercice),
            _str(a.methode),
            _str(a.taux),
            _money(a.montant_annuel),
            _money(a.cumul),
            _money(a.valeur_nette),
            _str(a.date_calcul),
        ]
        for a in rows_db
    ]
    return headers, rows


def fetch_tableau_amortissement_rows(
    db: Session, id_immobilisation: int
) -> tuple[Immobilisation | None, list[str], list[list[str]]]:
    im = (
        db.query(Immobilisation)
        .options(joinedload(Immobilisation.categorie))
        .filter(Immobilisation.id_immobilisation == id_immobilisation)
        .first()
    )
    if not im:
        return None, [], []

    amortissements = (
        db.query(Amortissement)
        .filter(Amortissement.id_immobilisation == id_immobilisation)
        .order_by(Amortissement.exercice)
        .all()
    )
    headers = ["Exercice", "Méthode", "Dotation ($)", "Cumul ($)", "VNC ($)", "Date calcul"]
    rows = [
        [
            _str(a.exercice),
            _str(a.methode),
            _money(a.montant_annuel),
            _money(a.cumul),
            _money(a.valeur_nette),
            _str(a.date_calcul),
        ]
        for a in amortissements
    ]
    return im, headers, rows


def fetch_pannes_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(Panne)
        .options(joinedload(Panne.immobilisation))
        .order_by(Panne.date_panne.desc())
        .all()
    )
    headers = ["Immobilisation", "Date", "Gravité", "Statut", "Description"]
    rows = [
        [
            _str(p.immobilisation.nom if p.immobilisation else p.id_immobilisation),
            _str(p.date_panne),
            _str(p.gravite),
            _str(p.statut),
            (_str(p.description)[:80] + "…") if p.description and len(p.description) > 80 else _str(p.description),
        ]
        for p in rows_db
    ]
    return headers, rows


def fetch_maintenances_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(Maintenance)
        .options(joinedload(Maintenance.immobilisation))
        .order_by(Maintenance.date_planifiee.desc())
        .all()
    )
    headers = [
        "Immobilisation",
        "Date planifiée",
        "Type",
        "Statut",
        "Coût prévu ($)",
        "Observation",
    ]
    rows = [
        [
            _str(m.immobilisation.nom if m.immobilisation else m.id_immobilisation),
            _str(m.date_planifiee),
            _str(m.type_maintenance),
            _str(m.statut),
            _money(m.cout_prevu),
            (_str(m.observation)[:60] + "…") if m.observation and len(m.observation) > 60 else _str(m.observation),
        ]
        for m in rows_db
    ]
    return headers, rows


def fetch_reparations_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(Reparation)
        .options(
            joinedload(Reparation.maintenance).joinedload(Maintenance.immobilisation)
        )
        .order_by(Reparation.date_realisation.desc())
        .all()
    )
    headers = ["Maintenance", "Date", "Coût ($)", "Description"]
    rows = []
    for r in rows_db:
        immo_name = "—"
        if r.maintenance and r.maintenance.immobilisation:
            immo_name = r.maintenance.immobilisation.nom
        rows.append(
            [
                immo_name,
                _str(r.date_realisation),
                _money(r.cout),
                (_str(r.description)[:60] + "…") if r.description and len(r.description) > 60 else _str(r.description),
            ]
        )
    return headers, rows


def fetch_stock_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(PieceRechange)
        .options(joinedload(PieceRechange.stock))
        .order_by(PieceRechange.nom_piece)
        .all()
    )
    headers = [
        "Référence",
        "Pièce",
        "Prix marché ($)",
        "Quantité dispo",
        "Seuil alerte",
    ]
    rows = []
    for p in rows_db:
        qty = p.stock.quantite_disponible if p.stock else 0
        seuil = p.stock.seuil_alerte if p.stock else "—"
        rows.append(
            [
                _str(p.reference_piece),
                _str(p.nom_piece),
                _money(p.prix_marche),
                _str(qty),
                _str(seuil),
            ]
        )
    return headers, rows


def fetch_mouvements_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(MouvementStock)
        .options(joinedload(MouvementStock.piece))
        .order_by(MouvementStock.date_mouvement.desc())
        .limit(500)
        .all()
    )
    headers = ["Date", "Pièce", "Type", "Quantité", "Motif"]
    rows = [
        [
            _str(m.date_mouvement),
            _str(m.piece.nom_piece if m.piece else m.id_piece),
            _str(m.type_mouvement),
            _str(m.quantite),
            (_str(m.motif)[:50] + "…") if m.motif and len(m.motif) > 50 else _str(m.motif),
        ]
        for m in rows_db
    ]
    return headers, rows


def fetch_demandes_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(DemandePiece)
        .options(joinedload(DemandePiece.piece))
        .order_by(DemandePiece.date_demande.desc())
        .all()
    )
    headers = ["Date", "Pièce", "Quantité", "Statut", "Motif"]
    rows = [
        [
            _str(d.date_demande),
            _str(d.piece.nom_piece if d.piece else d.id_piece),
            _str(d.quantite_demandee),
            _str(d.statut),
            (_str(d.motif)[:50] + "…") if d.motif and len(d.motif) > 50 else _str(d.motif),
        ]
        for d in rows_db
    ]
    return headers, rows


def fetch_decisions_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(Decision)
        .options(joinedload(Decision.immobilisation))
        .order_by(Decision.date_decision.desc())
        .all()
    )
    headers = [
        "Date",
        "Type",
        "Statut",
        "Immobilisation",
        "Montant validé ($)",
        "Motif",
    ]
    rows = [
        [
            _str(d.date_decision),
            _str(d.type_decision),
            _str(d.statut),
            _str(d.immobilisation.nom if d.immobilisation else "—"),
            _money(d.montant_valide),
            (_str(d.motif)[:50] + "…") if d.motif and len(d.motif) > 50 else _str(d.motif),
        ]
        for d in rows_db
    ]
    return headers, rows


def fetch_audit_rows(db: Session) -> tuple[list[str], list[list[str]]]:
    rows_db = (
        db.query(JournalActivite)
        .options(joinedload(JournalActivite.utilisateur))
        .order_by(JournalActivite.date_action.desc())
        .limit(500)
        .all()
    )
    headers = ["Date", "Utilisateur", "Action", "Entité", "Description"]
    rows = [
        [
            _str(j.date_action),
            _str(j.utilisateur.nom if j.utilisateur else j.id_utilisateur),
            _str(j.action),
            _str(j.entite_concernee),
            (_str(j.description)[:60] + "…") if j.description and len(j.description) > 60 else _str(j.description),
        ]
        for j in rows_db
    ]
    return headers, rows


def _latest_vnc_by_immo(db: Session) -> dict[int, Decimal]:
    amortissements = db.query(Amortissement).all()
    latest: dict[int, tuple[int, Decimal]] = {}
    for a in amortissements:
        key = a.id_immobilisation
        ex = a.exercice or 0
        if key not in latest or ex >= latest[key][0]:
            latest[key] = (ex, a.valeur_nette)
    return {k: v[1] for k, v in latest.items()}


def fetch_rapport_global_rows(db: Session) -> tuple[list[str], list[list[str]], dict[str, Any]]:
    immos = (
        db.query(Immobilisation)
        .options(joinedload(Immobilisation.categorie))
        .order_by(Immobilisation.nom)
        .all()
    )
    vnc_map = _latest_vnc_by_immo(db)
    total_achat = sum(float(im.valeur_achat or 0) for im in immos)
    total_vnc = sum(float(vnc_map.get(im.id_immobilisation, im.valeur_achat) or 0) for im in immos)

    stats = {
        "nb_immobilisations": len(immos),
        "valeur_totale_achat": total_achat,
        "vnc_totale": total_vnc,
        "nb_amortissements": db.query(Amortissement).count(),
        "nb_pannes": db.query(Panne).count(),
    }

    headers = [
        "Code inventaire",
        "Nom",
        "Catégorie",
        "Valeur achat ($)",
        "VNC ($)",
        "Statut",
    ]
    rows = [
        [
            _str(im.code_inventaire),
            _str(im.nom),
            _str(im.categorie.nom_categorie if im.categorie else None),
            _money(im.valeur_achat),
            _money(vnc_map.get(im.id_immobilisation, im.valeur_achat)),
            _str(im.statut),
        ]
        for im in immos
    ]
    return headers, rows, stats


# --- Génération PDF ---


def _build_table_pdf(
    title: str,
    headers: list[str],
    rows: list[list[str]],
    filename_prefix: str,
    *,
    landscape_mode: bool = False,
    subtitle: str | None = None,
) -> tuple[bytes, str]:
    builder = PdfBuilder(title, landscape_mode=landscape_mode, subtitle=subtitle)
    builder.add_table(headers, rows)
    buf = builder.build()
    return _pdf_response(buf, _filename(filename_prefix))


def export_immobilisations_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_immobilisations_rows(db)
    return _build_table_pdf(
        "État des immobilisations",
        headers,
        rows,
        "etat_immobilisations",
        landscape_mode=True,
    )


def export_amortissements_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_amortissements_rows(db)
    return _build_table_pdf(
        "État des amortissements",
        headers,
        rows,
        "etat_amortissements",
        landscape_mode=True,
    )


def export_tableau_amortissement_pdf(
    db: Session, id_immobilisation: int
) -> tuple[bytes, str] | None:
    im, headers, rows = fetch_tableau_amortissement_rows(db, id_immobilisation)
    if not im:
        return None
    subtitle = (
        f"Bien : {im.nom} — Code : {_str(im.code_inventaire)} — "
        f"Valeur d'achat : {_money(im.valeur_achat)}"
    )
    return _build_table_pdf(
        "Tableau d'amortissement",
        headers,
        rows,
        f"tableau_amortissement_{id_immobilisation}",
        subtitle=subtitle,
    )


def export_pannes_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_pannes_rows(db)
    return _build_table_pdf("État des pannes", headers, rows, "etat_pannes", landscape_mode=True)


def export_maintenances_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_maintenances_rows(db)
    return _build_table_pdf(
        "État des maintenances", headers, rows, "etat_maintenances", landscape_mode=True
    )


def export_reparations_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_reparations_rows(db)
    return _build_table_pdf(
        "État des réparations", headers, rows, "etat_reparations", landscape_mode=True
    )


def export_stock_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_stock_rows(db)
    return _build_table_pdf("État du stock des pièces", headers, rows, "etat_stock")


def export_mouvements_stock_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_mouvements_rows(db)
    return _build_table_pdf(
        "État des mouvements de stock",
        headers,
        rows,
        "etat_mouvements_stock",
        landscape_mode=True,
    )


def export_demandes_pieces_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_demandes_rows(db)
    return _build_table_pdf(
        "État des demandes de pièces",
        headers,
        rows,
        "etat_demandes_pieces",
        landscape_mode=True,
    )


def export_decisions_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_decisions_rows(db)
    return _build_table_pdf(
        "État des décisions", headers, rows, "etat_decisions", landscape_mode=True
    )


def export_audit_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows = fetch_audit_rows(db)
    return _build_table_pdf(
        "Journal d'activités / audit",
        headers,
        rows,
        "journal_audit",
        landscape_mode=True,
    )


def export_rapport_global_pdf(db: Session) -> tuple[bytes, str]:
    headers, rows, stats = fetch_rapport_global_rows(db)
    subtitle = (
        f"Immobilisations : {stats['nb_immobilisations']} — "
        f"Valeur totale d'achat : {_money(stats['valeur_totale_achat'])} — "
        f"VNC totale : {_money(stats['vnc_totale'])} — "
        f"Amortissements enregistrés : {stats['nb_amortissements']} — "
        f"Pannes déclarées : {stats['nb_pannes']}"
    )
    return _build_table_pdf(
        "Rapport global des immobilisations",
        headers,
        rows,
        "rapport_global_immobilisations",
        landscape_mode=True,
        subtitle=subtitle,
    )
