<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { FileText, Printer, Download, FolderOpen } from 'lucide-vue-next'
import { api } from '../api/client'
import { useCommandeStore } from '../stores/commandeStore'
import { formatDateFR, formatTND } from '../utils/formatters'
import { openOrPrintBonDeCommande } from '../utils/pdfGenerator'

const router = useRouter()
const store = useCommandeStore()
const commandes = ref([])
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    if (!store.societe) await store.initCatalogues()
    commandes.value = await api.listCommandes()
  } finally {
    loading.value = false
  }
})

async function ouvrirDansDashboard(id) {
  await store.loadExistingCommande(id)
  router.push('/')
}
</script>

<template>
  <div class="card">
    <div class="card-header">
      <h1 class="step-title">
        <FileText :size="20" />
        Historique des Devis &amp; Bons de Commande
      </h1>
    </div>

    <div v-if="loading" class="muted">Chargement...</div>

    <div v-else class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>N° Document</th>
            <th>Date</th>
            <th>Client</th>
            <th>Nb Meubles</th>
            <th class="num">Total HT</th>
            <th class="num">Total TTC</th>
            <th>Statut</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="c in commandes" :key="c.id">
            <td>
              <strong>{{ c.numero_bc || `Brouillon #${c.id}` }}</strong>
            </td>
            <td>{{ formatDateFR(c.date_validation || c.date_creation) }}</td>
            <td>
              {{ c.client?.nom }} {{ c.client?.prenom_ou_raison }}
              <div class="muted" style="font-size: 0.76rem">{{ c.client?.telephone }}</div>
            </td>
            <td>{{ c.lignes?.length || 0 }}</td>
            <td class="num">{{ formatTND(c.total_vente_ht_tnd) }}</td>
            <td class="num"><strong>{{ formatTND(c.total_ttc_tnd) }}</strong></td>
            <td>
              <span class="pill" :class="c.statut === 'validee' ? 'success' : 'accent'">
                {{ c.statut === 'validee' ? 'Validé' : 'Brouillon' }}
              </span>
            </td>
            <td>
              <div style="display: flex; gap: 0.4rem; flex-wrap: wrap">
                <button
                  type="button"
                  class="btn"
                  style="min-height: 36px"
                  @click="ouvrirDansDashboard(c.id)"
                >
                  <FolderOpen :size="15" /> Ouvrir
                </button>
                <button
                  v-if="c.lignes?.length"
                  type="button"
                  class="btn"
                  style="min-height: 36px"
                  @click="openOrPrintBonDeCommande(c, store.societe, 'open')"
                >
                  <Printer :size="15" /> Imprimer
                </button>
                <button
                  v-if="c.lignes?.length"
                  type="button"
                  class="btn btn-primary"
                  style="min-height: 36px"
                  @click="openOrPrintBonDeCommande(c, store.societe, 'download')"
                >
                  <Download :size="15" /> PDF
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="!commandes.length">
            <td colspan="8" class="muted" style="text-align: center; padding: 1.5rem">
              Aucun Bon de Commande enregistré pour le moment.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
