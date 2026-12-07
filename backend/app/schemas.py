from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# --- Paramètres Société ---
class ParametresSocieteBase(BaseModel):
    nom_commercial: str = Field(min_length=1, max_length=150)
    raison_sociale: str = Field(min_length=1, max_length=150)
    adresse: str = Field(min_length=1, max_length=255)
    matricule_fiscal: str = Field(min_length=1, max_length=80)
    registre_commerce: str = Field(min_length=1, max_length=80)
    telephone: str = Field(min_length=1, max_length=60)
    email: str = Field(min_length=1, max_length=120)
    tva_pct: float = Field(default=19.0, ge=0, le=100)
    marge_defaut_pct: float = Field(default=35.0, ge=0, le=500)
    validite_offre_jours: int = Field(default=15, ge=1, le=365)
    conditions_paiement_defaut: str = Field(min_length=1, max_length=255)
    delai_livraison_defaut: str = Field(min_length=1, max_length=120)


class ParametresSocieteOut(ParametresSocieteBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Clients ---
class ClientBase(BaseModel):
    nom: str = Field(min_length=1, max_length=150)
    prenom_ou_raison: str = Field(default="", max_length=150)
    telephone: str = Field(min_length=1, max_length=60)
    adresse: str = Field(default="", max_length=255)
    cin_ou_mf: str = Field(default="", max_length=80)
    email: str = Field(default="", max_length=120)
    notes: str = Field(default="")


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=150)
    prenom_ou_raison: str | None = Field(default=None, max_length=150)
    telephone: str | None = Field(default=None, min_length=1, max_length=60)
    adresse: str | None = Field(default=None, max_length=255)
    cin_ou_mf: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=120)
    notes: str | None = None


class ClientOut(ClientBase):
    id: int
    date_creation: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Matière (Panneaux) ---
class MatiereBase(BaseModel):
    type_panneau: str = Field(min_length=1, max_length=100)
    designation: str = Field(min_length=1, max_length=150)
    couleur: str = Field(min_length=1, max_length=100)
    code_decor: str = Field(default="", max_length=60)
    epaisseur_mm: int = Field(default=18, gt=0, le=100)
    longueur_mm: int = Field(gt=0, le=5000)
    largeur_mm: int = Field(gt=0, le=5000)
    prix_panneau_tnd: float = Field(gt=0)
    marge_perte_pct: float = Field(default=10.0, ge=0, le=100)
    longueur_rouleau_ml: float = Field(default=50.0, gt=0)
    prix_rouleau_tnd: float = Field(default=35.0, ge=0)
    surplus_chant_mm: float = Field(default=1.0, ge=0, le=20)
    marge_perte_chant_pct: float = Field(default=5.0, ge=0, le=100)
    stock_panneaux: int = Field(default=10, ge=0)
    actif: bool = True
    est_provisoire: bool = False


class MatiereCreate(MatiereBase):
    pass


class MatiereUpdate(BaseModel):
    type_panneau: str | None = None
    designation: str | None = None
    couleur: str | None = None
    code_decor: str | None = None
    epaisseur_mm: int | None = Field(default=None, gt=0)
    longueur_mm: int | None = Field(default=None, gt=0)
    largeur_mm: int | None = Field(default=None, gt=0)
    prix_panneau_tnd: float | None = Field(default=None, gt=0)
    marge_perte_pct: float | None = Field(default=None, ge=0, le=100)
    longueur_rouleau_ml: float | None = Field(default=None, gt=0)
    prix_rouleau_tnd: float | None = Field(default=None, ge=0)
    surplus_chant_mm: float | None = Field(default=None, ge=0)
    marge_perte_chant_pct: float | None = Field(default=None, ge=0, le=100)
    stock_panneaux: int | None = Field(default=None, ge=0)
    actif: bool | None = None
    est_provisoire: bool | None = None


class MatiereOut(MatiereBase):
    id: int
    surface_m2: float
    prix_m2_tnd: float
    prix_chant_ml_tnd: float
    model_config = ConfigDict(from_attributes=True)


# --- Quincaillerie ---
class QuincaillerieBase(BaseModel):
    categorie: str = Field(min_length=1, max_length=60)
    designation: str = Field(min_length=1, max_length=200)
    ref: str = Field(default="", max_length=80)
    code_promodar: str = Field(default="", max_length=80)
    prix_ht_tnd: float = Field(ge=0)
    unite: str = Field(default="pièce", max_length=30)
    actif: bool = True
    est_provisoire: bool = False


class QuincaillerieCreate(QuincaillerieBase):
    pass


class QuincaillerieUpdate(BaseModel):
    categorie: str | None = None
    designation: str | None = None
    ref: str | None = None
    code_promodar: str | None = None
    prix_ht_tnd: float | None = Field(default=None, ge=0)
    unite: str | None = None
    actif: bool | None = None
    est_provisoire: bool | None = None


class QuincaillerieOut(QuincaillerieBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Façades & Couleurs ---
class CouleurFacadeBase(BaseModel):
    nom_couleur: str = Field(min_length=1, max_length=120)
    code_hex: str = Field(default="#E5E0D8", max_length=16)
    code_ref: str = Field(default="", max_length=60)
    supplement_prix_m2_tnd: float = Field(default=0.0, ge=0)
    actif: bool = True


class CouleurFacadeCreate(CouleurFacadeBase):
    type_facade_id: int


class CouleurFacadeOut(CouleurFacadeBase):
    id: int
    type_facade_id: int
    model_config = ConfigDict(from_attributes=True)


class TypeFacadeBase(BaseModel):
    nom: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=255)
    epaisseur_mm: int = Field(default=18, gt=0)
    prix_m2_tnd: float = Field(gt=0)
    marge_perte_pct: float = Field(default=5.0, ge=0, le=100)
    actif: bool = True
    est_provisoire: bool = True


class TypeFacadeCreate(TypeFacadeBase):
    pass


class TypeFacadeUpdate(BaseModel):
    nom: str | None = None
    description: str | None = None
    epaisseur_mm: int | None = Field(default=None, gt=0)
    prix_m2_tnd: float | None = Field(default=None, gt=0)
    marge_perte_pct: float | None = Field(default=None, ge=0, le=100)
    actif: bool | None = None
    est_provisoire: bool | None = None


class TypeFacadeOut(TypeFacadeBase):
    id: int
    couleurs: list[CouleurFacadeOut] = []
    model_config = ConfigDict(from_attributes=True)


# --- Calcul & Lignes de Commande ---
TypeMeubleLiteral = Literal["meuble_bas", "meuble_haut", "dressing", "colonne"]


class CalculMeubleInput(BaseModel):
    matiere_id: int
    nom_meuble: str = Field(default="Meuble sur mesure", min_length=1, max_length=150)
    type_meuble: TypeMeubleLiteral = "meuble_bas"
    largeur_mm: int = Field(gt=0, le=4000)
    hauteur_mm: int = Field(gt=0, le=4000)
    profondeur_mm: int = Field(gt=0, le=2000)
    qte_tiroirs: int = Field(default=0, ge=0, le=20)
    qte_etageres: int = Field(default=1, ge=0, le=30)
    qte_portes: int = Field(default=1, ge=0, le=10)
    charniere_id: int | None = None
    nb_charnieres: int | None = Field(default=None, ge=0, le=40)
    coulisse_id: int | None = None
    avec_blumotion: bool = False
    avec_tip_on: bool = False
    type_facade_id: int | None = None
    couleur_facade_id: int | None = None
    quantite: int = Field(default=1, ge=1, le=500)
    marge_commerciale_pct: float | None = Field(default=None, ge=0, le=500)


class PieceDebitOut(BaseModel):
    designation: str
    longueur_mm: int
    largeur_mm: int
    quantite: int
    chant_long: int
    chant_larg: int
    surface_m2: float
    cout_matiere_tnd: float
    ml_chant: float
    cout_chant_tnd: float
    cout_total_tnd: float


class QuincaillerieLigneOut(BaseModel):
    designation: str
    ref: str
    code_promodar: str
    prix_unitaire_tnd: float
    quantite: int
    prix_total_tnd: float


class CalculMeubleResult(BaseModel):
    designation_generee: str
    pieces_debit: list[PieceDebitOut]
    surface_nette_m2: float
    surface_majoree_m2: float
    ml_chant_net: float
    ml_chant_majore: float
    cout_matiere_net_tnd: float
    cout_matiere_majore_tnd: float
    cout_chant_net_tnd: float
    cout_chant_majore_tnd: float
    cout_caisson_tnd: float
    quincaillerie_lignes: list[QuincaillerieLigneOut]
    cout_quincaillerie_tnd: float
    nb_charnieres_utilise: int
    surface_facade_m2: float
    cout_facade_tnd: float
    cout_revient_unitaire_tnd: float
    marge_commerciale_pct: float
    prix_vente_unitaire_ht_tnd: float
    total_ligne_ht_tnd: float
    panneaux_entiers_estimes: int
    rouleaux_entiers_estimes: int


class CommandeLigneOut(BaseModel):
    id: int
    commande_id: int
    matiere_id: int
    charniere_id: int | None
    coulisse_id: int | None
    type_facade_id: int | None
    couleur_facade_id: int | None
    nom_meuble: str
    type_meuble: str
    designation: str
    largeur_mm: int
    hauteur_mm: int
    profondeur_mm: int
    qte_tiroirs: int
    qte_etageres: int
    qte_portes: int
    nb_charnieres: int
    quantite: int
    cout_caisson_tnd: float
    cout_quincaillerie_tnd: float
    cout_facade_tnd: float
    cout_revient_unitaire_tnd: float
    prix_vente_unitaire_ht_tnd: float
    total_ligne_ht_tnd: float
    details_calcul: dict
    model_config = ConfigDict(from_attributes=True)


class CommandeCreate(BaseModel):
    client_id: int
    marge_commerciale_pct: float | None = Field(default=None, ge=0, le=500)
    tva_pct: float | None = Field(default=None, ge=0, le=100)
    validite_jours: int | None = Field(default=None, ge=1, le=365)
    conditions_paiement: str | None = None
    delai_livraison: str | None = None
    notes: str = ""


class CommandeUpdateMeta(BaseModel):
    marge_commerciale_pct: float | None = Field(default=None, ge=0, le=500)
    tva_pct: float | None = Field(default=None, ge=0, le=100)
    validite_jours: int | None = Field(default=None, ge=1, le=365)
    conditions_paiement: str | None = None
    delai_livraison: str | None = None
    notes: str | None = None


class CommandeOut(BaseModel):
    id: int
    numero_bc: str | None
    client_id: int
    statut: str
    date_creation: datetime
    date_validation: datetime | None
    validite_jours: int
    conditions_paiement: str
    delai_livraison: str
    marge_commerciale_pct: float
    tva_pct: float
    notes: str
    total_revient_ht_tnd: float
    total_vente_ht_tnd: float
    montant_tva_tnd: float
    total_ttc_tnd: float
    total_ttc_lettres: str = ""
    client: ClientOut
    lignes: list[CommandeLigneOut] = []
    model_config = ConfigDict(from_attributes=True)
