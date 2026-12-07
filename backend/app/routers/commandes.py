from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import (
    Client,
    Commande,
    CommandeLigne,
    CouleurFacade,
    Matiere,
    ParametresSociete,
    Quincaillerie,
    TypeFacade,
)
from app.schemas import (
    CalculMeubleInput,
    CalculMeubleResult,
    CommandeCreate,
    CommandeOut,
    CommandeUpdateMeta,
)
from app.services.pricing import (
    FacadeSpec,
    PanneauSpec,
    QuincaillerieRef,
    calculate_furniture_quote,
    tnd_to_french_words,
)

router = APIRouter(prefix="/api", tags=["Commandes & Calcul"])


def _load_standard_hardware(db: Session) -> dict[str, QuincaillerieRef]:
    """Charge la quincaillerie standard de montage (BASE GENE / acce) par référence."""
    items = list(db.scalars(select(Quincaillerie).where(Quincaillerie.actif.is_(True))))
    by_ref = {item.ref.upper(): item for item in items if item.ref}

    def to_ref(ref_code: str) -> QuincaillerieRef | None:
        obj = by_ref.get(ref_code.upper())
        if not obj:
            return None
        return QuincaillerieRef(
            designation=obj.designation,
            ref=obj.ref,
            code_promodar=obj.code_promodar,
            prix_ht_tnd=obj.prix_ht_tnd,
        )

    return {
        k: v
        for k, v in {
            "tourillon": to_ref("TOURILLON"),
            "vis_assemblage": to_ref("VIS-550"),
            "support_etagere": to_ref("SUP-ETAG"),
            "attache_element": to_ref("ATT-GD"),
            "pied_15cm": to_ref("22031003"),
            "base_pied": to_ref("23041002"),
            "embase": to_ref("174E6100"),
            "blumotion": to_ref("973A0500"),
            "tip_on": to_ref("956A1004"),
        }.items()
        if v is not None
    }


def _run_calculation(
    db: Session, payload: CalculMeubleInput, default_margin_pct: float
) -> CalculMeubleResult:
    matiere = db.get(Matiere, payload.matiere_id)
    if not matiere:
        raise HTTPException(status_code=404, detail="Panneau sélectionné introuvable")

    charniere_ref: QuincaillerieRef | None = None
    if payload.charniere_id is not None:
        ch = db.get(Quincaillerie, payload.charniere_id)
        if not ch:
            raise HTTPException(status_code=404, detail="Charnière introuvable")
        charniere_ref = QuincaillerieRef(
            designation=ch.designation,
            ref=ch.ref,
            code_promodar=ch.code_promodar,
            prix_ht_tnd=ch.prix_ht_tnd,
        )

    coulisse_ref: QuincaillerieRef | None = None
    if payload.coulisse_id is not None:
        cl = db.get(Quincaillerie, payload.coulisse_id)
        if not cl:
            raise HTTPException(status_code=404, detail="Coulisse introuvable")
        coulisse_ref = QuincaillerieRef(
            designation=cl.designation,
            ref=cl.ref,
            code_promodar=cl.code_promodar,
            prix_ht_tnd=cl.prix_ht_tnd,
        )
    elif payload.qte_tiroirs > 0:
        default_coulisse = db.scalar(
            select(Quincaillerie)
            .where(Quincaillerie.categorie == "coulisse", Quincaillerie.actif.is_(True))
            .order_by(Quincaillerie.id)
            .limit(1)
        )
        if default_coulisse:
            coulisse_ref = QuincaillerieRef(
                designation=default_coulisse.designation,
                ref=default_coulisse.ref,
                code_promodar=default_coulisse.code_promodar,
                prix_ht_tnd=default_coulisse.prix_ht_tnd,
            )

    facade_spec: FacadeSpec | None = None
    if payload.type_facade_id is not None:
        tf = db.get(TypeFacade, payload.type_facade_id)
        if not tf:
            raise HTTPException(status_code=404, detail="Type de façade introuvable")
        couleur_nom = "Standard"
        supp_m2 = 0.0
        if payload.couleur_facade_id is not None:
            cf = db.get(CouleurFacade, payload.couleur_facade_id)
            if not cf or cf.type_facade_id != tf.id:
                raise HTTPException(
                    status_code=400,
                    detail="La couleur sélectionnée n'appartient pas à ce type de façade",
                )
            couleur_nom = cf.nom_couleur
            supp_m2 = cf.supplement_prix_m2_tnd
        facade_spec = FacadeSpec(
            type_nom=tf.nom,
            couleur_nom=couleur_nom,
            prix_m2_tnd=tf.prix_m2_tnd,
            supplement_couleur_m2_tnd=supp_m2,
            marge_perte_pct=tf.marge_perte_pct,
        )

    panneau_spec = PanneauSpec(
        designation=matiere.designation,
        couleur=matiere.couleur,
        longueur_mm=matiere.longueur_mm,
        largeur_mm=matiere.largeur_mm,
        prix_panneau_tnd=matiere.prix_panneau_tnd,
        marge_perte_pct=matiere.marge_perte_pct,
        longueur_rouleau_ml=matiere.longueur_rouleau_ml,
        prix_rouleau_tnd=matiere.prix_rouleau_tnd,
        surplus_chant_mm=matiere.surplus_chant_mm,
        marge_perte_chant_pct=matiere.marge_perte_chant_pct,
    )

    marge = (
        payload.marge_commerciale_pct
        if payload.marge_commerciale_pct is not None
        else default_margin_pct
    )

    return calculate_furniture_quote(
        panneau=panneau_spec,
        nom_meuble=payload.nom_meuble,
        type_meuble=payload.type_meuble,
        largeur_mm=payload.largeur_mm,
        hauteur_mm=payload.hauteur_mm,
        profondeur_mm=payload.profondeur_mm,
        qte_tiroirs=payload.qte_tiroirs,
        qte_etageres=payload.qte_etageres,
        qte_portes=payload.qte_portes,
        quantite=payload.quantite,
        marge_commerciale_pct=marge,
        charniere=charniere_ref,
        nb_charnieres=payload.nb_charnieres,
        coulisse=coulisse_ref,
        facade=facade_spec,
        standard_hardware=_load_standard_hardware(db),
        avec_blumotion=payload.avec_blumotion,
        avec_tip_on=payload.avec_tip_on,
    )


def _recompute_commande_totals(cmd: Commande) -> None:
    total_revient = 0.0
    total_vente_ht = 0.0
    for ligne in cmd.lignes:
        total_revient += ligne.cout_revient_unitaire_tnd * ligne.quantite
        total_vente_ht += ligne.total_ligne_ht_tnd
    cmd.total_revient_ht_tnd = round(total_revient, 3)
    cmd.total_vente_ht_tnd = round(total_vente_ht, 3)
    cmd.montant_tva_tnd = round(cmd.total_vente_ht_tnd * (cmd.tva_pct / 100.0), 3)
    cmd.total_ttc_tnd = round(cmd.total_vente_ht_tnd + cmd.montant_tva_tnd, 3)


def _to_commande_out(cmd: Commande) -> CommandeOut:
    out = CommandeOut.model_validate(cmd)
    out.total_ttc_lettres = tnd_to_french_words(out.total_ttc_tnd)
    return out


def _get_commande_or_404(db: Session, commande_id: int) -> Commande:
    stmt = (
        select(Commande)
        .options(selectinload(Commande.client), selectinload(Commande.lignes))
        .where(Commande.id == commande_id)
        .execution_options(populate_existing=True)
    )
    cmd = db.scalar(stmt)
    if not cmd:
        raise HTTPException(status_code=404, detail="Commande introuvable")
    return cmd


@router.post("/calculer", response_model=CalculMeubleResult)
def preview_calcul_meuble(payload: CalculMeubleInput, db: Session = Depends(get_db)):
    params = db.scalar(select(ParametresSociete).limit(1))
    default_margin = params.marge_defaut_pct if params else 35.0
    return _run_calculation(db, payload, default_margin)


@router.get("/commandes", response_model=list[CommandeOut])
def list_commandes(db: Session = Depends(get_db)):
    stmt = (
        select(Commande)
        .options(selectinload(Commande.client), selectinload(Commande.lignes))
        .order_by(Commande.id.desc())
    )
    return [_to_commande_out(c) for c in db.scalars(stmt)]


@router.post("/commandes", response_model=CommandeOut, status_code=201)
def create_commande(payload: CommandeCreate, db: Session = Depends(get_db)):
    client = db.get(Client, payload.client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client introuvable")
    params = db.scalar(select(ParametresSociete).limit(1))

    cmd = Commande(
        client_id=client.id,
        statut="brouillon",
        validite_jours=payload.validite_jours
        or (params.validite_offre_jours if params else 15),
        conditions_paiement=payload.conditions_paiement
        or (
            params.conditions_paiement_defaut
            if params
            else "50% à la commande, 50% à la livraison"
        ),
        delai_livraison=payload.delai_livraison
        or (params.delai_livraison_defaut if params else "3 à 4 semaines"),
        marge_commerciale_pct=(
            payload.marge_commerciale_pct
            if payload.marge_commerciale_pct is not None
            else (params.marge_defaut_pct if params else 35.0)
        ),
        tva_pct=(
            payload.tva_pct
            if payload.tva_pct is not None
            else (params.tva_pct if params else 19.0)
        ),
        notes=payload.notes,
    )
    db.add(cmd)
    db.commit()
    return _to_commande_out(_get_commande_or_404(db, cmd.id))


@router.get("/commandes/{commande_id}", response_model=CommandeOut)
def get_commande(commande_id: int, db: Session = Depends(get_db)):
    return _to_commande_out(_get_commande_or_404(db, commande_id))


@router.patch("/commandes/{commande_id}", response_model=CommandeOut)
def update_commande_meta(
    commande_id: int, payload: CommandeUpdateMeta, db: Session = Depends(get_db)
):
    cmd = _get_commande_or_404(db, commande_id)
    old_margin = cmd.marge_commerciale_pct
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(cmd, k, v)

    # Si la marge a changé, recalculer le prix de vente HT de chaque ligne
    if cmd.marge_commerciale_pct != old_margin:
        for ligne in cmd.lignes:
            pu_ht = round(
                ligne.cout_revient_unitaire_tnd * (1.0 + cmd.marge_commerciale_pct / 100.0),
                3,
            )
            ligne.prix_vente_unitaire_ht_tnd = pu_ht
            ligne.total_ligne_ht_tnd = round(pu_ht * ligne.quantite, 3)

    _recompute_commande_totals(cmd)
    db.commit()
    return _to_commande_out(_get_commande_or_404(db, cmd.id))


@router.post("/commandes/{commande_id}/lignes", response_model=CommandeOut, status_code=201)
def add_meuble_to_panier(
    commande_id: int, payload: CalculMeubleInput, db: Session = Depends(get_db)
):
    cmd = _get_commande_or_404(db, commande_id)
    if cmd.statut == "validee":
        raise HTTPException(
            status_code=400,
            detail="Ce Bon de Commande est déjà validé. Créez un nouveau Bon de Commande.",
        )

    calc = _run_calculation(db, payload, cmd.marge_commerciale_pct)
    ligne = CommandeLigne(
        commande_id=cmd.id,
        matiere_id=payload.matiere_id,
        charniere_id=payload.charniere_id,
        coulisse_id=payload.coulisse_id,
        type_facade_id=payload.type_facade_id,
        couleur_facade_id=payload.couleur_facade_id,
        nom_meuble=payload.nom_meuble,
        type_meuble=payload.type_meuble,
        designation=calc.designation_generee,
        largeur_mm=payload.largeur_mm,
        hauteur_mm=payload.hauteur_mm,
        profondeur_mm=payload.profondeur_mm,
        qte_tiroirs=payload.qte_tiroirs,
        qte_etageres=payload.qte_etageres,
        qte_portes=payload.qte_portes,
        nb_charnieres=calc.nb_charnieres_utilise,
        quantite=payload.quantite,
        cout_caisson_tnd=calc.cout_caisson_tnd,
        cout_quincaillerie_tnd=calc.cout_quincaillerie_tnd,
        cout_facade_tnd=calc.cout_facade_tnd,
        cout_revient_unitaire_tnd=calc.cout_revient_unitaire_tnd,
        prix_vente_unitaire_ht_tnd=calc.prix_vente_unitaire_ht_tnd,
        total_ligne_ht_tnd=calc.total_ligne_ht_tnd,
        details_calcul=calc.model_dump(),
    )
    db.add(ligne)
    db.flush()
    db.expire(cmd, ["lignes"])

    cmd = _get_commande_or_404(db, cmd.id)
    _recompute_commande_totals(cmd)
    db.commit()
    return _to_commande_out(_get_commande_or_404(db, cmd.id))


@router.patch(
    "/commandes/{commande_id}/lignes/{ligne_id}/quantite", response_model=CommandeOut
)
def update_ligne_quantite(
    commande_id: int, ligne_id: int, quantite: int, db: Session = Depends(get_db)
):
    if quantite < 1 or quantite > 500:
        raise HTTPException(status_code=400, detail="Quantité invalide (1 à 500)")
    cmd = _get_commande_or_404(db, commande_id)
    ligne = next((l for l in cmd.lignes if l.id == ligne_id), None)
    if not ligne:
        raise HTTPException(status_code=404, detail="Ligne introuvable")
    ligne.quantite = quantite
    ligne.total_ligne_ht_tnd = round(ligne.prix_vente_unitaire_ht_tnd * quantite, 3)
    _recompute_commande_totals(cmd)
    db.commit()
    return _to_commande_out(_get_commande_or_404(db, cmd.id))


@router.delete("/commandes/{commande_id}/lignes/{ligne_id}", response_model=CommandeOut)
def remove_meuble_from_panier(
    commande_id: int, ligne_id: int, db: Session = Depends(get_db)
):
    cmd = _get_commande_or_404(db, commande_id)
    ligne = next((l for l in cmd.lignes if l.id == ligne_id), None)
    if not ligne:
        raise HTTPException(status_code=404, detail="Ligne introuvable")
    db.delete(ligne)
    db.flush()
    db.expire(cmd, ["lignes"])
    cmd = _get_commande_or_404(db, cmd.id)
    _recompute_commande_totals(cmd)
    db.commit()
    return _to_commande_out(_get_commande_or_404(db, cmd.id))


@router.post("/commandes/{commande_id}/valider", response_model=CommandeOut)
def valider_bon_de_commande(commande_id: int, db: Session = Depends(get_db)):
    """Attribue un numéro chronologique officiel BC-YYYY-XXXX au Bon de Commande."""
    cmd = _get_commande_or_404(db, commande_id)
    if not cmd.lignes:
        raise HTTPException(
            status_code=400, detail="Impossible de valider un panier vide."
        )
    if cmd.statut == "validee" and cmd.numero_bc:
        return _to_commande_out(cmd)

    year = datetime.now(UTC).year
    prefix = f"BC-{year}-"
    existing_nums = list(
        db.scalars(
            select(Commande.numero_bc).where(Commande.numero_bc.like(f"{prefix}%"))
        )
    )
    max_seq = 0
    for num in existing_nums:
        if num and num.startswith(prefix):
            try:
                max_seq = max(max_seq, int(num.removeprefix(prefix)))
            except ValueError:
                pass

    cmd.numero_bc = f"{prefix}{max_seq + 1:04d}"
    cmd.statut = "validee"
    cmd.date_validation = datetime.now(UTC)
    _recompute_commande_totals(cmd)
    db.commit()
    return _to_commande_out(_get_commande_or_404(db, cmd.id))
