from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import (
    Client,
    CouleurFacade,
    Matiere,
    ParametresSociete,
    Quincaillerie,
    TypeFacade,
)


def seed_database(db: Session) -> None:
    """
    Peuple la base de données avec :
    - Les paramètres de la société 'Ébène Cuisine et Dressing' (Tour Bleue, Hammamet)
    - Les panneaux de l'Excel (2500x1820 à 190 TND) + formats 2800x2070 provisoires
    - Toute la quincaillerie exacte des onglets 'acce' et 'BASE GENE' + coulisses provisoires
    - Les types de façades et leurs couleurs liées pour la sélection synchronisée
    """
    if db.scalar(select(ParametresSociete.id).limit(1)) is None:
        db.add(
            ParametresSociete(
                nom_commercial=settings.company_name,
                raison_sociale=f"{settings.company_parent} — {settings.company_name}",
                adresse=settings.company_address,
                matricule_fiscal=settings.company_mf,
                registre_commerce=settings.company_rc,
                telephone=settings.company_phone,
                email=settings.company_email,
                tva_pct=settings.default_tva_pct,
                marge_defaut_pct=settings.default_margin_pct,
                validite_offre_jours=15,
                conditions_paiement_defaut="50% à la commande, 50% à la livraison",
                delai_livraison_defaut="3 à 4 semaines",
            )
        )

    if db.scalar(select(Matiere.id).limit(1)) is None:
        panneaux = [
            # Exactement issu de BASE GENE / sauverg (2500 x 1820 à 190 TND)
            Matiere(
                type_panneau="Stratifié",
                designation="Panneau Stratifié Blanc Standard (2500mm)",
                couleur="Blanc Mat",
                code_decor="STR-BL-2500",
                epaisseur_mm=18,
                longueur_mm=2500,
                largeur_mm=1820,
                prix_panneau_tnd=190.00,
                marge_perte_pct=10.0,
                longueur_rouleau_ml=50.0,
                prix_rouleau_tnd=35.0,
                surplus_chant_mm=1.0,
                marge_perte_chant_pct=5.0,
                stock_panneaux=24,
                est_provisoire=False,
            ),
            Matiere(
                type_panneau="Stratifié",
                designation="Panneau Stratifié Cachemire / Crème (2500mm)",
                couleur="Crème Cachemire",
                code_decor="STR-CR-2500",
                epaisseur_mm=18,
                longueur_mm=2500,
                largeur_mm=1820,
                prix_panneau_tnd=195.00,
                marge_perte_pct=10.0,
                longueur_rouleau_ml=50.0,
                prix_rouleau_tnd=38.0,
                surplus_chant_mm=1.0,
                marge_perte_chant_pct=5.0,
                stock_panneaux=16,
                est_provisoire=True,
            ),
            Matiere(
                type_panneau="Stratifié",
                designation="Panneau Stratifié Chêne Naturel (2500mm)",
                couleur="Chêne Naturel",
                code_decor="STR-CH-2500",
                epaisseur_mm=18,
                longueur_mm=2500,
                largeur_mm=1820,
                prix_panneau_tnd=205.00,
                marge_perte_pct=10.0,
                longueur_rouleau_ml=50.0,
                prix_rouleau_tnd=40.0,
                surplus_chant_mm=1.0,
                marge_perte_chant_pct=5.0,
                stock_panneaux=14,
                est_provisoire=True,
            ),
            Matiere(
                type_panneau="Mélaminé",
                designation="Mélaminé Blanc Grand Format (2800mm)",
                couleur="Blanc Alpin",
                code_decor="MEL-BL-2800",
                epaisseur_mm=18,
                longueur_mm=2800,
                largeur_mm=2070,
                prix_panneau_tnd=255.00,
                marge_perte_pct=10.0,
                longueur_rouleau_ml=50.0,
                prix_rouleau_tnd=35.0,
                surplus_chant_mm=1.0,
                marge_perte_chant_pct=5.0,
                stock_panneaux=12,
                est_provisoire=True,
            ),
            Matiere(
                type_panneau="Mélaminé",
                designation="Mélaminé Gris Anthracite (2800mm)",
                couleur="Gris Anthracite",
                code_decor="MEL-GA-2800",
                epaisseur_mm=18,
                longueur_mm=2800,
                largeur_mm=2070,
                prix_panneau_tnd=275.00,
                marge_perte_pct=10.0,
                longueur_rouleau_ml=50.0,
                prix_rouleau_tnd=42.0,
                surplus_chant_mm=1.0,
                marge_perte_chant_pct=5.0,
                stock_panneaux=9,
                est_provisoire=True,
            ),
            Matiere(
                type_panneau="MDF Hydrofuge",
                designation="MDF Hydrofuge Spécial Cuisine (2500mm)",
                couleur="Vert Hydrofuge Brut",
                code_decor="MDF-HY-2500",
                epaisseur_mm=18,
                longueur_mm=2500,
                largeur_mm=1820,
                prix_panneau_tnd=220.00,
                marge_perte_pct=10.0,
                longueur_rouleau_ml=50.0,
                prix_rouleau_tnd=35.0,
                surplus_chant_mm=1.0,
                marge_perte_chant_pct=5.0,
                stock_panneaux=15,
                est_provisoire=True,
            ),
        ]
        db.add_all(panneaux)

    if db.scalar(select(Quincaillerie.id).limit(1)) is None:
        items_quincaillerie = [
            # --- Charnières exactes de l'onglet 'acce' ---
            Quincaillerie(
                categorie="charniere",
                designation="CHARNIERE (Aviser)",
                ref="75T1550",
                code_promodar="7096875",
                prix_ht_tnd=5.012,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="CHARNIERE (Inserta)",
                ref="75T1590B",
                code_promodar="6779663",
                prix_ht_tnd=6.864,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="CHARNIERE (insert) frein intégré",
                ref="71B3590",
                code_promodar="7001730",
                prix_ht_tnd=14.751,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="CHARNIERE (a viser) frein intégré",
                ref="71B3550",
                code_promodar="8884623",
                prix_ht_tnd=12.009,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="CLIP top sans ressort pour tip on À visser (2 vis)",
                ref="70T3550.TL",
                code_promodar="9001883",
                prix_ht_tnd=6.446,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="CLIP top sans ressort pour tip on insert",
                ref="70T3590.TL",
                code_promodar="9001953",
                prix_ht_tnd=9.112,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="SANS",
                ref="SANS",
                code_promodar="",
                prix_ht_tnd=0.000,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="CLIP top 155° (Sans frein intégré) colonne anglaise",
                ref="71T7550",
                code_promodar="8161439",
                prix_ht_tnd=27.659,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="charniere",
                designation="CHARNIERE CLIP TOP NR ONYX",
                ref="71B3550-ONYX",
                code_promodar="2550728",
                prix_ht_tnd=13.351,
                est_provisoire=False,
            ),
            # --- Embases & amortisseurs (acce + BASE GENE) ---
            Quincaillerie(
                categorie="embase",
                designation="Embase Vis + chevilles pré-montées",
                ref="174E6100",
                code_promodar="9120278",
                prix_ht_tnd=1.279,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="amortisseur",
                designation="BLUMOTION (insert)",
                ref="973A0500",
                code_promodar="7196933",
                prix_ht_tnd=6.263,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="amortisseur",
                designation="TIP ON",
                ref="956A1004",
                code_promodar="",
                prix_ht_tnd=3.532,
                est_provisoire=False,
            ),
            # --- Quincaillerie caisson (BASE GENE) ---
            Quincaillerie(
                categorie="visserie",
                designation="Tourillon bois",
                ref="TOURILLON",
                code_promodar="",
                prix_ht_tnd=0.130,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="visserie",
                designation="Vis à bois Blanc 3,16",
                ref="VIS-316",
                code_promodar="",
                prix_ht_tnd=0.011,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="visserie",
                designation="Vis assemblage 5.50",
                ref="VIS-550",
                code_promodar="",
                prix_ht_tnd=0.450,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="support",
                designation="Support étagère",
                ref="SUP-ETAG",
                code_promodar="",
                prix_ht_tnd=0.033,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="support",
                designation="Attache élément G+D",
                ref="ATT-GD",
                code_promodar="",
                prix_ht_tnd=3.909,
                unite="paire",
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="pied",
                designation="Pied de 15 cm",
                ref="22031003",
                code_promodar="",
                prix_ht_tnd=0.549,
                est_provisoire=False,
            ),
            Quincaillerie(
                categorie="pied",
                designation="Base pied carré",
                ref="23041002",
                code_promodar="",
                prix_ht_tnd=0.730,
                est_provisoire=False,
            ),
            # --- Coulisses tiroirs provisoires (à ajuster selon factures Promodar) ---
            Quincaillerie(
                categorie="coulisse",
                designation="Coulisse Tiroir Télescopique à billes 450mm (paire)",
                ref="COUL-TEL-450",
                code_promodar="PROV-001",
                prix_ht_tnd=18.500,
                unite="paire",
                est_provisoire=True,
            ),
            Quincaillerie(
                categorie="coulisse",
                designation="Coulisse Blum Tandem Frein Intégré 500mm (paire)",
                ref="560H5000B",
                code_promodar="PROV-002",
                prix_ht_tnd=62.000,
                unite="paire",
                est_provisoire=True,
            ),
            Quincaillerie(
                categorie="coulisse",
                designation="Kit Tiroir Blum Tandembox Antaro M 500mm",
                ref="ANTARO-M-500",
                code_promodar="PROV-003",
                prix_ht_tnd=115.000,
                unite="kit",
                est_provisoire=True,
            ),
        ]
        db.add_all(items_quincaillerie)

    if db.scalar(select(TypeFacade.id).limit(1)) is None:
        facades_data = [
            (
                "Mélaminé Structuré",
                "Façade économique finition bois ou unie",
                18,
                58.0,
                [
                    ("Blanc Polaire", "#F8F7F4", "FAC-MEL-BL", 0.0),
                    ("Chêne Bardolino", "#C8A97E", "FAC-MEL-CB", 6.0),
                    ("Noyer Canaletto", "#73513A", "FAC-MEL-NC", 8.0),
                    ("Gris Perle", "#C9CBC8", "FAC-MEL-GP", 4.0),
                ],
            ),
            (
                "Acrylique Haute Brillance",
                "Finition miroir anti-UV pour cuisines modernes",
                18,
                115.0,
                [
                    ("Blanc Pur Brillant", "#FFFFFF", "FAC-ACR-BL", 0.0),
                    ("Crème Vanille", "#EFE6D5", "FAC-ACR-CR", 0.0),
                    ("Gris Anthracite Brillant", "#3B3E42", "FAC-ACR-GA", 5.0),
                    ("Noir Intense Brillant", "#1B1C1E", "FAC-ACR-NR", 8.0),
                ],
            ),
            (
                "MDF Laqué Mat / Satiné",
                "Laquage polyuréthane haute qualité (couleurs sur mesure)",
                19,
                145.0,
                [
                    ("Blanc Mat Soie", "#F4F2ED", "FAC-LAQ-BL", 0.0),
                    ("Cachemire Mat", "#D6CBBF", "FAC-LAQ-CA", 5.0),
                    ("Vert Sauge Mat", "#8FA189", "FAC-LAQ-VS", 10.0),
                    ("Bleu Nuit Mat", "#223347", "FAC-LAQ-BN", 10.0),
                    ("Gris Taupe Mat", "#8B837B", "FAC-LAQ-GT", 5.0),
                ],
            ),
            (
                "Polymère / PVC Thermoformé",
                "Façade moulurée ou cadre néo-classique",
                19,
                105.0,
                [
                    ("Blanc Cassé Satiné", "#F0ECE1", "FAC-POL-BC", 0.0),
                    ("Beige Sables d'Hammamet", "#DFD3BE", "FAC-POL-BS", 4.0),
                    ("Gris Flannel", "#76797C", "FAC-POL-GF", 4.0),
                ],
            ),
            (
                "Stratifié HPL Fenix / SuperMat",
                "Surface nanotechnologique anti-traces de doigts",
                18,
                160.0,
                [
                    ("Noir Ingo", "#1F2022", "FAC-FNX-NR", 10.0),
                    ("Beige Arizona", "#C9B99F", "FAC-FNX-BA", 5.0),
                    ("Blanc Kos", "#F2F1EC", "FAC-FNX-BK", 0.0),
                ],
            ),
        ]
        for nom, desc, ep, prix, couleurs in facades_data:
            tf = TypeFacade(
                nom=nom,
                description=desc,
                epaisseur_mm=ep,
                prix_m2_tnd=prix,
                marge_perte_pct=5.0,
                est_provisoire=True,
            )
            for c_nom, c_hex, c_ref, c_supp in couleurs:
                tf.couleurs.append(
                    CouleurFacade(
                        nom_couleur=c_nom,
                        code_hex=c_hex,
                        code_ref=c_ref,
                        supplement_prix_m2_tnd=c_supp,
                    )
                )
            db.add(tf)

    if db.scalar(select(Client.id).limit(1)) is None:
        db.add(
            Client(
                nom="Ben Salem",
                prenom_ou_raison="Youssef",
                telephone="+216 98 000 000",
                adresse="Avenue des Nations Unies, Hammamet",
                cin_ou_mf="08123456",
                email="youssef.bensalem@exemple.tn",
                notes="Client exemple pour test rapide",
            )
        )

    db.commit()
