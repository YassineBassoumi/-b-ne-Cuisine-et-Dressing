from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import (
    CouleurFacade,
    Matiere,
    ParametresSociete,
    Quincaillerie,
    TypeFacade,
)
from app.schemas import (
    CouleurFacadeCreate,
    CouleurFacadeOut,
    MatiereCreate,
    MatiereOut,
    MatiereUpdate,
    ParametresSocieteBase,
    ParametresSocieteOut,
    QuincaillerieCreate,
    QuincaillerieOut,
    QuincaillerieUpdate,
    TypeFacadeCreate,
    TypeFacadeOut,
    TypeFacadeUpdate,
)

router = APIRouter(prefix="/api", tags=["Catalogue"])


# --- Paramètres Société ---
@router.get("/parametres-societe", response_model=ParametresSocieteOut)
def get_parametres_societe(db: Session = Depends(get_db)):
    params = db.scalar(select(ParametresSociete).limit(1))
    if not params:
        raise HTTPException(status_code=404, detail="Paramètres société non initialisés")
    return params


@router.put("/parametres-societe", response_model=ParametresSocieteOut)
def update_parametres_societe(
    payload: ParametresSocieteBase, db: Session = Depends(get_db)
):
    params = db.scalar(select(ParametresSociete).limit(1))
    if not params:
        params = ParametresSociete(**payload.model_dump())
        db.add(params)
    else:
        for k, v in payload.model_dump().items():
            setattr(params, k, v)
    db.commit()
    db.refresh(params)
    return params


# --- Matière (Panneaux) ---
@router.get("/matiere", response_model=list[MatiereOut])
def list_matiere(
    only_active: bool = True,
    longueur_mm: int | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(Matiere).order_by(Matiere.type_panneau, Matiere.longueur_mm, Matiere.id)
    if only_active:
        stmt = stmt.where(Matiere.actif.is_(True))
    if longueur_mm is not None:
        stmt = stmt.where(Matiere.longueur_mm == longueur_mm)
    return list(db.scalars(stmt))


@router.post("/matiere", response_model=MatiereOut, status_code=201)
def create_matiere(payload: MatiereCreate, db: Session = Depends(get_db)):
    item = Matiere(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/matiere/{matiere_id}", response_model=MatiereOut)
def update_matiere(
    matiere_id: int, payload: MatiereUpdate, db: Session = Depends(get_db)
):
    item = db.get(Matiere, matiere_id)
    if not item:
        raise HTTPException(status_code=404, detail="Panneau introuvable")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


# --- Quincaillerie (Charnières, Coulisses, Visserie...) ---
@router.get("/quincaillerie", response_model=list[QuincaillerieOut])
def list_quincaillerie(
    categorie: str | None = None,
    q: str = Query(default="", description="Recherche avancée par nom, REF ou Code Promodar"),
    only_active: bool = True,
    db: Session = Depends(get_db),
):
    stmt = select(Quincaillerie).order_by(Quincaillerie.categorie, Quincaillerie.designation)
    if only_active:
        stmt = stmt.where(Quincaillerie.actif.is_(True))
    if categorie:
        stmt = stmt.where(Quincaillerie.categorie == categorie)
    if q.strip():
        like = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Quincaillerie.designation.ilike(like),
                Quincaillerie.ref.ilike(like),
                Quincaillerie.code_promodar.ilike(like),
            )
        )
    return list(db.scalars(stmt))


@router.post("/quincaillerie", response_model=QuincaillerieOut, status_code=201)
def create_quincaillerie(payload: QuincaillerieCreate, db: Session = Depends(get_db)):
    item = Quincaillerie(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/quincaillerie/{item_id}", response_model=QuincaillerieOut)
def update_quincaillerie(
    item_id: int, payload: QuincaillerieUpdate, db: Session = Depends(get_db)
):
    item = db.get(Quincaillerie, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Article quincaillerie introuvable")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


# --- Façades & Couleurs synchronisées ---
@router.get("/facades", response_model=list[TypeFacadeOut])
def list_facades(only_active: bool = True, db: Session = Depends(get_db)):
    stmt = (
        select(TypeFacade)
        .options(selectinload(TypeFacade.couleurs))
        .order_by(TypeFacade.nom)
    )
    if only_active:
        stmt = stmt.where(TypeFacade.actif.is_(True))
    return list(db.scalars(stmt))


@router.post("/facades", response_model=TypeFacadeOut, status_code=201)
def create_type_facade(payload: TypeFacadeCreate, db: Session = Depends(get_db)):
    item = TypeFacade(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/facades/{facade_id}", response_model=TypeFacadeOut)
def update_type_facade(
    facade_id: int, payload: TypeFacadeUpdate, db: Session = Depends(get_db)
):
    item = db.get(TypeFacade, facade_id)
    if not item:
        raise HTTPException(status_code=404, detail="Type de façade introuvable")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


@router.get("/facades/{facade_id}/couleurs", response_model=list[CouleurFacadeOut])
def list_couleurs_par_facade(facade_id: int, db: Session = Depends(get_db)):
    stmt = (
        select(CouleurFacade)
        .where(CouleurFacade.type_facade_id == facade_id, CouleurFacade.actif.is_(True))
        .order_by(CouleurFacade.nom_couleur)
    )
    return list(db.scalars(stmt))


@router.post("/facades/couleurs", response_model=CouleurFacadeOut, status_code=201)
def create_couleur_facade(payload: CouleurFacadeCreate, db: Session = Depends(get_db)):
    tf = db.get(TypeFacade, payload.type_facade_id)
    if not tf:
        raise HTTPException(status_code=404, detail="Type de façade parent introuvable")
    couleur = CouleurFacade(**payload.model_dump())
    db.add(couleur)
    db.commit()
    db.refresh(couleur)
    return couleur
