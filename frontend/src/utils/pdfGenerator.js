import pdfMake from 'pdfmake/build/pdfmake'
import * as pdfFonts from 'pdfmake/build/vfs_fonts'
import { formatDateFR, formatTND, tndToFrenchWords } from './formatters'

// Initialisation robuste des polices PDFMake sous Vite
const vfs =
  pdfFonts?.pdfMake?.vfs ||
  pdfFonts?.default?.pdfMake?.vfs ||
  pdfFonts?.vfs ||
  (typeof window !== 'undefined' ? window.pdfMake?.vfs : undefined)

if (vfs) {
  pdfMake.vfs = vfs
}

/**
 * Génère le Bon de Commande conforme aux obligations commerciales et fiscales tunisiennes :
 * - Affiche UNIQUEMENT le Prix de Vente HT et TTC (jamais le coût de revient atelier)
 * - En-tête société complet (MF, RC, Tour Bleue Hammamet)
 * - Coordonnées client (Nom, Prénom/Raison, Adresse, CIN/MF, Tél)
 * - Numéro chronologique, Date, Validité de l'offre
 * - Tableau des prestations (Désignation, Qté, PU HT, Total HT)
 * - Total HT, TVA 19%, Net à payer TTC en chiffres et en toutes lettres
 * - Modalités de paiement, Délai de livraison, Mention "Bon pour accord" + Date / Signature / Cachet
 */
export function buildBonDeCommandeDefinition(commande, societe) {
  const client = commande.client || {}
  const numeroDoc = commande.numero_bc || `DEVIS-BROUILLON-${commande.id}`
  const dateDoc = formatDateFR(commande.date_validation || commande.date_creation)
  const totalTTCLettres =
    commande.total_ttc_lettres || tndToFrenchWords(commande.total_ttc_tnd)

  const tableBody = [
    [
      { text: 'Désignation des prestations', style: 'th' },
      { text: 'Qté', style: 'th', alignment: 'center' },
      { text: 'P.U. HT (TND)', style: 'th', alignment: 'right' },
      { text: 'Montant HT (TND)', style: 'th', alignment: 'right' },
    ],
    ...(commande.lignes || []).map((ligne, idx) => [
      {
        text: `${idx + 1}. ${ligne.designation}`,
        fontSize: 9,
        margin: [0, 3, 0, 3],
      },
      { text: String(ligne.quantite), alignment: 'center', fontSize: 9 },
      {
        text: formatTND(ligne.prix_vente_unitaire_ht_tnd).replace(' TND', ''),
        alignment: 'right',
        fontSize: 9,
      },
      {
        text: formatTND(ligne.total_ligne_ht_tnd).replace(' TND', ''),
        alignment: 'right',
        bold: true,
        fontSize: 9,
      },
    ]),
  ]

  return {
    pageSize: 'A4',
    pageMargins: [32, 32, 32, 42],
    content: [
      // En-tête Société + Titre Document
      {
        columns: [
          {
            width: '58%',
            stack: [
              {
                text: (societe?.nom_commercial || 'Ébène Cuisine et Dressing').toUpperCase(),
                fontSize: 15,
                bold: true,
                color: '#1F1B18',
              },
              {
                text: societe?.raison_sociale || 'Univers Crème — Ébène Cuisine et Dressing',
                fontSize: 9.5,
                color: '#B37835',
                bold: true,
                margin: [0, 2, 0, 4],
              },
              { text: `Adresse : ${societe?.adresse || 'Tour Bleue, Hammamet, Tunisie'}`, fontSize: 8.5 },
              {
                text: `MF : ${societe?.matricule_fiscal || '—'}   |   RC : ${societe?.registre_commerce || '—'}`,
                fontSize: 8.5,
                margin: [0, 1, 0, 1],
              },
              {
                text: `Tél : ${societe?.telephone || '—'}   |   Email : ${societe?.email || '—'}`,
                fontSize: 8.5,
              },
            ],
          },
          {
            width: '42%',
            table: {
              widths: ['*'],
              body: [
                [
                  {
                    stack: [
                      {
                        text: 'BON DE COMMANDE',
                        fontSize: 13,
                        bold: true,
                        color: '#FFFFFF',
                        alignment: 'center',
                      },
                      {
                        text: `N° ${numeroDoc}`,
                        fontSize: 10.5,
                        bold: true,
                        color: '#EFE8DC',
                        alignment: 'center',
                        margin: [0, 2, 0, 0],
                      },
                    ],
                    fillColor: '#1F1B18',
                    margin: [6, 8, 6, 8],
                  },
                ],
                [
                  {
                    stack: [
                      { text: `Date : ${dateDoc}`, fontSize: 9 },
                      {
                        text: `Validité de l'offre : Valable ${commande.validite_jours || 15} jours`,
                        fontSize: 9,
                        margin: [0, 2, 0, 0],
                      },
                    ],
                    fillColor: '#FAF8F5',
                    margin: [6, 6, 6, 6],
                  },
                ],
              ],
            },
            layout: 'lightHorizontalLines',
          },
        ],
      },

      // Bloc Informations Client
      {
        margin: [0, 14, 0, 12],
        table: {
          widths: ['*'],
          body: [
            [
              {
                stack: [
                  {
                    text: 'CLIENT / MAÎTRE D’OUVRAGE',
                    fontSize: 8.5,
                    bold: true,
                    color: '#B37835',
                    margin: [0, 0, 0, 3],
                  },
                  {
                    columns: [
                      {
                        width: '55%',
                        stack: [
                          {
                            text: `${client.nom || ''} ${client.prenom_ou_raison || ''}`.trim(),
                            fontSize: 10.5,
                            bold: true,
                          },
                          {
                            text: `Adresse : ${client.adresse || 'Non renseignée'}`,
                            fontSize: 9,
                            margin: [0, 2, 0, 0],
                          },
                        ],
                      },
                      {
                        width: '45%',
                        stack: [
                          { text: `Téléphone : ${client.telephone || '—'}`, fontSize: 9 },
                          {
                            text: `CIN / MF : ${client.cin_ou_mf || '—'}`,
                            fontSize: 9,
                            margin: [0, 2, 0, 0],
                          },
                        ],
                      },
                    ],
                  },
                ],
                fillColor: '#FAF8F5',
                margin: [8, 7, 8, 7],
              },
            ],
          ],
        },
        layout: {
          hLineColor: () => '#E5DFD5',
          vLineColor: () => '#E5DFD5',
        },
      },

      // Tableau des Prestations
      {
        table: {
          headerRows: 1,
          widths: ['*', 38, 82, 92],
          body: tableBody,
        },
        layout: {
          fillColor: (rowIndex) => (rowIndex === 0 ? '#1F1B18' : rowIndex % 2 === 0 ? '#FAF8F5' : null),
          hLineColor: () => '#E5DFD5',
          vLineColor: () => '#E5DFD5',
        },
      },

      // Totaux HT / TVA / TTC
      {
        margin: [0, 14, 0, 10],
        columns: [
          {
            width: '54%',
            stack: [
              {
                text: 'Conditions commerciales :',
                fontSize: 9,
                bold: true,
                margin: [0, 0, 0, 3],
              },
              {
                text: `• Modalités de paiement : ${commande.conditions_paiement || '50% à la commande, 50% à la livraison'}`,
                fontSize: 8.5,
              },
              {
                text: `• Délai de livraison estimé : ${commande.delai_livraison || '3 à 4 semaines'}`,
                fontSize: 8.5,
                margin: [0, 2, 0, 0],
              },
              ...(commande.notes
                ? [{ text: `• Notes : ${commande.notes}`, fontSize: 8.5, margin: [0, 2, 0, 0] }]
                : []),
            ],
          },
          {
            width: '46%',
            table: {
              widths: ['*', 95],
              body: [
                [
                  { text: 'Total Hors Taxes (HT)', fontSize: 9.5 },
                  { text: formatTND(commande.total_vente_ht_tnd), alignment: 'right', fontSize: 9.5 },
                ],
                [
                  { text: `TVA (${commande.tva_pct ?? 19}%)`, fontSize: 9.5 },
                  { text: formatTND(commande.montant_tva_tnd), alignment: 'right', fontSize: 9.5 },
                ],
                [
                  {
                    text: 'NET À PAYER TTC',
                    fontSize: 10.5,
                    bold: true,
                    color: '#FFFFFF',
                    fillColor: '#1F1B18',
                  },
                  {
                    text: formatTND(commande.total_ttc_tnd),
                    alignment: 'right',
                    fontSize: 10.5,
                    bold: true,
                    color: '#FFFFFF',
                    fillColor: '#1F1B18',
                  },
                ],
              ],
            },
            layout: 'lightHorizontalLines',
          },
        ],
      },

      // Arrêté en toutes lettres
      {
        margin: [0, 6, 0, 18],
        padding: [8, 6],
        text: [
          { text: 'Arrêté le présent Bon de Commande à la somme TTC de : ', fontSize: 9 },
          { text: totalTTCLettres, fontSize: 9.5, bold: true },
        ],
      },

      // Mention légale "Bon pour accord" + Date + Signature & Cachet
      {
        columns: [
          {
            width: '50%',
            stack: [
              { text: 'Signature & Cachet Société', fontSize: 9, bold: true },
              {
                text: societe?.nom_commercial || 'Ébène Cuisine et Dressing',
                fontSize: 8.5,
                color: '#6B635B',
                margin: [0, 2, 0, 38],
              },
              { text: '..................................................', fontSize: 8.5, color: '#AAA' },
            ],
          },
          {
            width: '50%',
            table: {
              widths: ['*'],
              body: [
                [
                  {
                    stack: [
                      { text: 'BON POUR ACCORD', fontSize: 9.5, bold: true, color: '#1F1B18' },
                      {
                        text: 'Date : ____ / ____ / ________',
                        fontSize: 8.5,
                        margin: [0, 6, 0, 28],
                      },
                      {
                        text: 'Signature et Cachet du Client :',
                        fontSize: 8.5,
                        color: '#6B635B',
                      },
                    ],
                    margin: [8, 6, 8, 10],
                  },
                ],
              ],
            },
            layout: {
              hLineColor: () => '#C7BFB4',
              vLineColor: () => '#C7BFB4',
            },
          },
        ],
      },
    ],
    footer: (currentPage, pageCount) => ({
      text: `${societe?.nom_commercial || 'Ébène Cuisine et Dressing'} — ${societe?.adresse || 'Tour Bleue, Hammamet'} — Page ${currentPage} / ${pageCount}`,
      alignment: 'center',
      fontSize: 7.5,
      color: '#888',
      margin: [0, 10, 0, 0],
    }),
    styles: {
      th: {
        fontSize: 9,
        bold: true,
        color: '#FFFFFF',
        margin: [0, 4, 0, 4],
      },
    },
    defaultStyle: {
      font: 'Roboto',
    },
  }
}

export function openOrPrintBonDeCommande(commande, societe, mode = 'open') {
  const docDef = buildBonDeCommandeDefinition(commande, societe)
  const pdf = pdfMake.createPdf(docDef)
  if (mode === 'download') {
    const filename = `${commande.numero_bc || `Devis_${commande.id}`}.pdf`
    pdf.download(filename)
  } else if (mode === 'print') {
    pdf.print()
  } else {
    pdf.open()
  }
}
