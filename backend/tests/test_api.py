import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.routers.catalogue import (
    list_couleurs_par_facade,
    list_facades,
    list_matiere,
    list_quincaillerie,
)
from app.routers.clients import create_client
from app.routers.commandes import (
    add_meuble_to_panier,
    create_commande,
    valider_bon_de_commande,
)
from app.schemas import CalculMeubleInput, ClientCreate, CommandeCreate
from app.seed import seed_database


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite://")
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as db:
        seed_database(db)
        yield db


def test_full_workflow_client_panneau_meuble_panier_bon_commande(db_session):
    # 1. Créer un nouveau client
    cl = create_client(
        ClientCreate(
            nom="Trabelsi",
            prenom_ou_raison="Sami",
            telephone="+216 55 123 456",
            adresse="Hammamet Nord",
            cin_ou_mf="09876543",
        ),
        db=db_session,
    )
    assert cl.id is not None

    # 2. Récupérer les panneaux (dont 2500mm)
    panneaux = list_matiere(only_active=True, longueur_mm=None, db=db_session)
    assert any(p.longueur_mm == 2500 for p in panneaux)
    panneau_2500 = next(p for p in panneaux if p.longueur_mm == 2500)

    # 3. Recherche avancée quincaillerie (par REF ou Code Promodar)
    charnieres = list_quincaillerie(
        categorie="charniere", q="71B3590", only_active=True, db=db_session
    )
    assert len(charnieres) == 1
    assert charnieres[0].code_promodar == "7001730"

    # 4. Façades & couleurs synchronisées
    facades = list_facades(only_active=True, db=db_session)
    facade = facades[0]
    couleurs = list_couleurs_par_facade(facade_id=facade.id, db=db_session)
    assert len(couleurs) > 0

    # 5. Créer la commande (panier) pour ce client
    cmd = create_commande(CommandeCreate(client_id=cl.id), db=db_session)
    assert cmd.statut == "brouillon"

    # 6. Ajouter un dressing avec 3 tiroirs et 4 étagères
    cmd = add_meuble_to_panier(
        commande_id=cmd.id,
        payload=CalculMeubleInput(
            matiere_id=panneau_2500.id,
            nom_meuble="Caisson Dressing",
            type_meuble="dressing",
            largeur_mm=800,
            hauteur_mm=2400,
            profondeur_mm=600,
            qte_tiroirs=3,
            qte_etageres=4,
            qte_portes=2,
            charniere_id=charnieres[0].id,
            type_facade_id=facade.id,
            couleur_facade_id=couleurs[0].id,
            quantite=1,
        ),
        db=db_session,
    )
    assert len(cmd.lignes) == 1
    assert cmd.total_vente_ht_tnd > 0
    assert cmd.montant_tva_tnd == pytest.approx(cmd.total_vente_ht_tnd * 0.19, abs=0.01)
    assert cmd.total_ttc_tnd == pytest.approx(
        cmd.total_vente_ht_tnd + cmd.montant_tva_tnd, abs=0.01
    )
    assert "Dinars" in cmd.total_ttc_lettres

    # 7. Valider le Bon de Commande (numéro séquentiel chronologique)
    val = valider_bon_de_commande(commande_id=cmd.id, db=db_session)
    assert val.statut == "validee"
    assert val.numero_bc is not None and val.numero_bc.startswith("BC-")
