from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class ParametresSociete(Base):
    """Informations légales et paramètres commerciaux pour le Bon de Commande."""

    __tablename__ = "parametres_societe"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom_commercial: Mapped[str] = mapped_column(String(150), nullable=False)
    raison_sociale: Mapped[str] = mapped_column(String(150), nullable=False)
    adresse: Mapped[str] = mapped_column(String(255), nullable=False)
    matricule_fiscal: Mapped[str] = mapped_column(String(80), nullable=False)
    registre_commerce: Mapped[str] = mapped_column(String(80), nullable=False)
    telephone: Mapped[str] = mapped_column(String(60), nullable=False)
    email: Mapped[str] = mapped_column(String(120), nullable=False)
    tva_pct: Mapped[float] = mapped_column(Float, default=19.0, nullable=False)
    marge_defaut_pct: Mapped[float] = mapped_column(Float, default=35.0, nullable=False)
    validite_offre_jours: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    conditions_paiement_defaut: Mapped[str] = mapped_column(
        String(255),
        default="50% à la commande, 50% à la livraison",
        nullable=False,
    )
    delai_livraison_defaut: Mapped[str] = mapped_column(
        String(120),
        default="3 à 4 semaines",
        nullable=False,
    )


class Client(Base):
    """Fiche client (particulier ou professionnel)."""

    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    prenom_ou_raison: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    telephone: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    adresse: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    cin_ou_mf: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    email: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    commandes: Mapped[list["Commande"]] = relationship(back_populates="client")


class Matiere(Base):
    """Table 'matiere' : panneaux en stock, dimensions (2500mm / 2800mm), couleurs et couvre-chant."""

    __tablename__ = "matiere"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    type_panneau: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    designation: Mapped[str] = mapped_column(String(150), nullable=False)
    couleur: Mapped[str] = mapped_column(String(100), nullable=False)
    code_decor: Mapped[str] = mapped_column(String(60), default="", nullable=False)
    epaisseur_mm: Mapped[int] = mapped_column(Integer, default=18, nullable=False)
    longueur_mm: Mapped[int] = mapped_column(Integer, nullable=False)
    largeur_mm: Mapped[int] = mapped_column(Integer, nullable=False)
    prix_panneau_tnd: Mapped[float] = mapped_column(Float, nullable=False)
    marge_perte_pct: Mapped[float] = mapped_column(Float, default=10.0, nullable=False)

    # Paramètres couvre-chant associé au panneau (onglet BASE GENE / sauverg)
    longueur_rouleau_ml: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    prix_rouleau_tnd: Mapped[float] = mapped_column(Float, default=35.0, nullable=False)
    surplus_chant_mm: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    marge_perte_chant_pct: Mapped[float] = mapped_column(Float, default=5.0, nullable=False)

    stock_panneaux: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    est_provisoire: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    @property
    def surface_m2(self) -> float:
        return (self.longueur_mm * self.largeur_mm) / 1_000_000.0

    @property
    def prix_m2_tnd(self) -> float:
        surf = self.surface_m2
        return (self.prix_panneau_tnd / surf) if surf > 0 else 0.0

    @property
    def prix_chant_ml_tnd(self) -> float:
        return (
            self.prix_rouleau_tnd / self.longueur_rouleau_ml
            if self.longueur_rouleau_ml > 0
            else 0.0
        )


class Quincaillerie(Base):
    """Table 'quincaillerie' : charnières, embases, coulisses, visserie, pieds (onglet acce + BASE GENE)."""

    __tablename__ = "quincaillerie"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    categorie: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    designation: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    ref: Mapped[str] = mapped_column(String(80), default="", nullable=False, index=True)
    code_promodar: Mapped[str] = mapped_column(String(80), default="", nullable=False, index=True)
    prix_ht_tnd: Mapped[float] = mapped_column(Float, nullable=False)
    unite: Mapped[str] = mapped_column(String(30), default="pièce", nullable=False)
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    est_provisoire: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class TypeFacade(Base):
    """Types de façade (Laqué, Acrylique, Mélaminé, Polymère, Stratifié HPL...)."""

    __tablename__ = "types_facade"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    epaisseur_mm: Mapped[int] = mapped_column(Integer, default=18, nullable=False)
    prix_m2_tnd: Mapped[float] = mapped_column(Float, nullable=False)
    marge_perte_pct: Mapped[float] = mapped_column(Float, default=5.0, nullable=False)
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    est_provisoire: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    couleurs: Mapped[list["CouleurFacade"]] = relationship(
        back_populates="type_facade", cascade="all, delete-orphan"
    )


class CouleurFacade(Base):
    """Couleurs reliées à un type de façade pour la sélection synchronisée en cascade."""

    __tablename__ = "couleurs_facade"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    type_facade_id: Mapped[int] = mapped_column(
        ForeignKey("types_facade.id", ondelete="CASCADE"), nullable=False, index=True
    )
    nom_couleur: Mapped[str] = mapped_column(String(120), nullable=False)
    code_hex: Mapped[str] = mapped_column(String(16), default="#E5E0D8", nullable=False)
    code_ref: Mapped[str] = mapped_column(String(60), default="", nullable=False)
    supplement_prix_m2_tnd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    actif: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    type_facade: Mapped["TypeFacade"] = relationship(back_populates="couleurs")


class Commande(Base):
    """Bon de Commande / Panier client avec numérotation chronologique."""

    __tablename__ = "commandes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    numero_bc: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True, index=True)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id"), nullable=False, index=True
    )
    statut: Mapped[str] = mapped_column(String(30), default="brouillon", nullable=False)
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    date_validation: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    validite_jours: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    conditions_paiement: Mapped[str] = mapped_column(
        String(255), default="50% à la commande, 50% à la livraison", nullable=False
    )
    delai_livraison: Mapped[str] = mapped_column(
        String(120), default="3 à 4 semaines", nullable=False
    )
    marge_commerciale_pct: Mapped[float] = mapped_column(Float, default=35.0, nullable=False)
    tva_pct: Mapped[float] = mapped_column(Float, default=19.0, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    total_revient_ht_tnd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_vente_ht_tnd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    montant_tva_tnd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_ttc_tnd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    client: Mapped["Client"] = relationship(back_populates="commandes")
    lignes: Mapped[list["CommandeLigne"]] = relationship(
        back_populates="commande", cascade="all, delete-orphan", order_by="CommandeLigne.id"
    )


class CommandeLigne(Base):
    """Meuble configuré et ajouté au panier d'une commande."""

    __tablename__ = "commande_lignes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    commande_id: Mapped[int] = mapped_column(
        ForeignKey("commandes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    matiere_id: Mapped[int] = mapped_column(ForeignKey("matiere.id"), nullable=False)
    charniere_id: Mapped[int | None] = mapped_column(ForeignKey("quincaillerie.id"), nullable=True)
    coulisse_id: Mapped[int | None] = mapped_column(ForeignKey("quincaillerie.id"), nullable=True)
    type_facade_id: Mapped[int | None] = mapped_column(ForeignKey("types_facade.id"), nullable=True)
    couleur_facade_id: Mapped[int | None] = mapped_column(
        ForeignKey("couleurs_facade.id"), nullable=True
    )

    nom_meuble: Mapped[str] = mapped_column(String(150), nullable=False)
    type_meuble: Mapped[str] = mapped_column(String(40), default="meuble_bas", nullable=False)
    designation: Mapped[str] = mapped_column(String(400), nullable=False)

    largeur_mm: Mapped[int] = mapped_column(Integer, nullable=False)
    hauteur_mm: Mapped[int] = mapped_column(Integer, nullable=False)
    profondeur_mm: Mapped[int] = mapped_column(Integer, nullable=False)

    qte_tiroirs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    qte_etageres: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    qte_portes: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    nb_charnieres: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    quantite: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    cout_caisson_tnd: Mapped[float] = mapped_column(Float, nullable=False)
    cout_quincaillerie_tnd: Mapped[float] = mapped_column(Float, nullable=False)
    cout_facade_tnd: Mapped[float] = mapped_column(Float, nullable=False)
    cout_revient_unitaire_tnd: Mapped[float] = mapped_column(Float, nullable=False)

    prix_vente_unitaire_ht_tnd: Mapped[float] = mapped_column(Float, nullable=False)
    total_ligne_ht_tnd: Mapped[float] = mapped_column(Float, nullable=False)

    details_calcul: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    commande: Mapped["Commande"] = relationship(back_populates="lignes")
