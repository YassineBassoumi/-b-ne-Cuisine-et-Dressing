<script setup>
import { ref } from 'vue'
import { ShoppingBag, Trash2, Printer, Download, CheckCircle, Plus } from 'lucide-vue-next'
import { formatTND } from '../utils/formatters'
import { openOrPrintBonDeCommande } from '../utils/pdfGenerator'

const props = defineProps({
  commande: { type: Object, default: null },
  societe: { type: Object, default: null },
  modeClientMasque: Boolean,
})

const emit = defineEmits(['update-qty', 'remove-ligne', 'update-meta', 'valider', 'nouveau-panier'])

const validating = ref(false)
const err = ref('')

async function onValiderEtImprimer(mode = 'open') {
  if (!props.commande || !props.commande.lignes?.length) return
  err.value = ''
  validating.value = true
  try {
    let cmd = props.commande
    if (cmd.statut !== 'validee') {
      cmd = await new Promise((resolve, reject) => {
        emit('valider', { resolve, reject })
      })
    }
    openOrPrintBonDeCommande(cmd, props.societe, mode)
  } catch (e) {
    err.value = e.message || 'Erreur lors de la validation.'
  } finally {
    validating.value = false
  }
}

function previewPDF() {
  if (!props.commande || !props.commande.lignes?.length) return
  openOrPrintBonDeCommande(props.commande, props.societe, 'open')
}
</script>

<template>
  <aside class="card" style="position: sticky; top: 76px">
    <div class="card-header">
      <h2 class="step-title">
        <ShoppingBag :size="19" />
        Panier &amp; Bon de Commande
      </h2>
      <span v-if="commande?.numero_bc" class="pill success">
        {{ commande.numero_bc }}
      </span>
      <span v-else-if="commande" class="pill accent">Brouillon</span>
    </div>

    <div v-if="err" class="alert alert-error">{{ err }}</div>

    <div v-if="!commande" class="muted" style="padding: 1.5rem 0; text-align: center">
      Créez ou sélectionnez un client pour démarrer son panier.
    </div>

    <template v-else>
      <div
        style="
          padding: 0.65rem 0.8rem;
          border-radius: 9px;
          background: var(--surface-soft);
          border: 1px solid var(--border);
          margin-bottom: 0.85rem;
        "
      >
        <div style="font-weight: 700">
          {{ commande.client.nom }} {{ commande.client.prenom_ou_raison }}
        </div>
        <div class="muted" style="font-size: 0.8rem">
          Tél : {{ commande.client.telephone }}
          <template v-if="commande.client.cin_ou_mf"> · CIN/MF : {{ commande.client.cin_ou_mf }}</template>
        </div>
      </div>

      <!-- Paramètres commerciaux rapides -->
      <div class="form-grid" style="margin-bottom: 0.85rem">
        <div class="field" v-if="!modeClientMasque">
          <label>Marge commerciale (%)</label>
          <input
            type="number"
            min="0"
            max="300"
            class="input"
            :value="commande.marge_commerciale_pct"
            @change="emit('update-meta', { marge_commerciale_pct: Number($event.target.value) })"
          />
        </div>
        <div class="field">
          <label>Validité offre (jours)</label>
          <input
            type="number"
            min="1"
            max="365"
            class="input"
            :value="commande.validite_jours"
            @change="emit('update-meta', { validite_jours: Number($event.target.value) })"
          />
        </div>
      </div>

      <!-- Lignes du panier -->
      <div v-if="!commande.lignes.length" class="alert alert-info">
        Panier vide. Configurez un meuble à gauche puis cliquez sur « Ajouter au panier ».
      </div>

      <div v-else style="display: flex; flex-direction: column; gap: 0.6rem; max-height: 360px; overflow-y: auto">
        <div
          v-for="(l, idx) in commande.lignes"
          :key="l.id"
          style="
            padding: 0.7rem;
            border: 1px solid var(--border);
            border-radius: 9px;
            background: #fff;
          "
        >
          <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 0.5rem">
            <div style="font-size: 0.85rem; font-weight: 600">
              {{ idx + 1 }}. {{ l.nom_meuble }}
              <span class="muted" style="font-weight: 400">
                ({{ l.largeur_mm }}×{{ l.hauteur_mm }}×{{ l.profondeur_mm }})
              </span>
            </div>
            <button
              v-if="commande.statut !== 'validee'"
              type="button"
              class="btn btn-danger-ghost"
              title="Retirer du panier"
              @click="emit('remove-ligne', l.id)"
            >
              <Trash2 :size="15" />
            </button>
          </div>
          <div class="muted" style="font-size: 0.76rem; margin: 0.25rem 0 0.45rem">
            {{ l.designation }}
          </div>
          <div style="display: flex; justify-content: space-between; align-items: center">
            <div style="display: flex; align-items: center; gap: 0.4rem">
              <span class="muted" style="font-size: 0.78rem">Qté :</span>
              <input
                type="number"
                min="1"
                max="500"
                class="input"
                style="width: 68px; min-height: 34px; padding: 0.2rem 0.45rem"
                :disabled="commande.statut === 'validee'"
                :value="l.quantite"
                @change="emit('update-qty', { id: l.id, quantite: Number($event.target.value) })"
              />
            </div>
            <div style="text-align: right">
              <div style="font-weight: 700">{{ formatTND(l.total_ligne_ht_tnd) }}</div>
              <div class="muted" style="font-size: 0.74rem">
                P.U. HT : {{ formatTND(l.prix_vente_unitaire_ht_tnd) }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Totaux -->
      <div
        v-if="commande.lignes.length"
        style="
          margin-top: 0.9rem;
          padding-top: 0.85rem;
          border-top: 2px solid var(--border);
          display: flex;
          flex-direction: column;
          gap: 0.35rem;
        "
      >
        <div v-if="!modeClientMasque" style="display: flex; justify-content: space-between" class="muted">
          <span>Coût de revient total atelier</span>
          <span>{{ formatTND(commande.total_revient_ht_tnd) }}</span>
        </div>
        <div style="display: flex; justify-content: space-between">
          <span>Total HT</span>
          <strong>{{ formatTND(commande.total_vente_ht_tnd) }}</strong>
        </div>
        <div style="display: flex; justify-content: space-between">
          <span>TVA ({{ commande.tva_pct }}%)</span>
          <strong>{{ formatTND(commande.montant_tva_tnd) }}</strong>
        </div>
        <div
          style="
            display: flex;
            justify-content: space-between;
            font-size: 1.15rem;
            padding: 0.55rem 0.7rem;
            border-radius: 8px;
            background: var(--ebene);
            color: #fff;
            margin-top: 0.25rem;
          "
        >
          <strong>Net à Payer TTC</strong>
          <strong>{{ formatTND(commande.total_ttc_tnd) }}</strong>
        </div>
        <div class="muted" style="font-size: 0.78rem; font-style: italic">
          {{ commande.total_ttc_lettres }}
        </div>
      </div>

      <!-- Actions Bon de Commande -->
      <div style="display: flex; flex-direction: column; gap: 0.5rem; margin-top: 1rem">
        <button
          type="button"
          class="btn btn-primary"
          :disabled="!commande.lignes.length || validating"
          @click="onValiderEtImprimer('open')"
        >
          <CheckCircle :size="18" />
          {{
            commande.statut === 'validee'
              ? `Afficher Bon de Commande (${commande.numero_bc})`
              : 'Valider & Générer Bon de Commande (PDF)'
          }}
        </button>

        <div style="display: flex; gap: 0.5rem">
          <button
            type="button"
            class="btn"
            style="flex: 1"
            :disabled="!commande.lignes.length"
            @click="previewPDF"
          >
            <Printer :size="16" /> Aperçu / Imprimer
          </button>
          <button
            type="button"
            class="btn"
            style="flex: 1"
            :disabled="!commande.lignes.length"
            @click="onValiderEtImprimer('download')"
          >
            <Download :size="16" /> Télécharger PDF
          </button>
        </div>

        <button
          v-if="commande.statut === 'validee'"
          type="button"
          class="btn btn-dark"
          @click="emit('nouveau-panier')"
        >
          <Plus :size="16" /> Nouveau Bon de Commande pour ce client
        </button>
      </div>
    </template>
  </aside>
</template>
