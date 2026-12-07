import pytest

from app.services.pricing import (
    FacadeSpec,
    PanneauSpec,
    QuincaillerieRef,
    calculate_furniture_quote,
    tnd_to_french_words,
)


def _excel_panneau() -> PanneauSpec:
    return PanneauSpec(
        designation="Panneau Stratifié Blanc Standard (2500mm)",
        couleur="Blanc Mat",
        longueur_mm=2500,
        largeur_mm=1820,
        prix_panneau_tnd=190.0,
        marge_perte_pct=10.0,
        longueur_rouleau_ml=50.0,
        prix_rouleau_tnd=35.0,
        surplus_chant_mm=1.0,
        marge_perte_chant_pct=5.0,
    )


def test_panel_unit_metrics_match_excel():
    panneau = _excel_panneau()
    assert panneau.surface_m2 == pytest.approx(4.550, rel=1e-4)
    assert panneau.prix_m2_tnd == pytest.approx(41.75824, rel=1e-4)
    assert panneau.prix_chant_ml_tnd == pytest.approx(0.700, rel=1e-4)


def test_meuble_bas_300_matches_excel_with_corrected_shelf():
    """
    Vérifie le calcul complet d'un Meuble Bas 300x720x590 avec 1 étagère de 590mm,
    charnière 75T1550 (5.012) + embase 174E6100 (1.279) et quincaillerie BASE GENE.
    """
    panneau = _excel_panneau()
    standard_hw = {
        "tourillon": QuincaillerieRef("Tourillon", "TOURILLON", "", 0.130),
        "vis_assemblage": QuincaillerieRef("Vis assemblage 5.50", "VIS-550", "", 0.450),
        "support_etagere": QuincaillerieRef("Support étagère", "SUP-ETAG", "", 0.033),
        "pied_15cm": QuincaillerieRef("Pied de 15 cm", "22031003", "", 0.549),
        "base_pied": QuincaillerieRef("Base pied carré", "23041002", "", 0.730),
        "embase": QuincaillerieRef("Embase", "174E6100", "9120278", 1.279),
    }
    charniere = QuincaillerieRef("CHARNIERE (Aviser)", "75T1550", "7096875", 5.012)
    facade = FacadeSpec(
        type_nom="MDF Laqué Mat",
        couleur_nom="Blanc Mat Soie",
        prix_m2_tnd=145.0,
        supplement_couleur_m2_tnd=0.0,
        marge_perte_pct=5.0,
    )

    res = calculate_furniture_quote(
        panneau=panneau,
        nom_meuble="Meuble Bas 300",
        type_meuble="meuble_bas",
        largeur_mm=300,
        hauteur_mm=720,
        profondeur_mm=590,
        qte_tiroirs=0,
        qte_etageres=1,
        qte_portes=1,
        quantite=1,
        marge_commerciale_pct=35.0,
        charniere=charniere,
        facade=facade,
        standard_hardware=standard_hw,
    )

    # 2 côtés (0.8496) + 1 bas (0.177) + 2 bandes (0.060) + 1 étagère (0.177) = 1.2636 m² net
    assert res.surface_nette_m2 == pytest.approx(1.2636, abs=1e-4)
    assert res.nb_charnieres_utilise == 2
    assert res.surface_facade_m2 == pytest.approx(0.216, abs=1e-4)
    assert res.cout_facade_tnd == pytest.approx(0.216 * 145.0 * 1.05, abs=0.01)
    assert res.prix_vente_unitaire_ht_tnd == pytest.approx(
        res.cout_revient_unitaire_tnd * 1.35, abs=0.01
    )


def test_tnd_to_french_words():
    assert tnd_to_french_words(0.0) == "Zéro Dinar"
    assert (
        tnd_to_french_words(1245.350)
        == "Mille deux cent quarante-cinq Dinars et trois cent cinquante Millimes"
    )
    assert tnd_to_french_words(80.000) == "Quatre-vingts Dinars"
