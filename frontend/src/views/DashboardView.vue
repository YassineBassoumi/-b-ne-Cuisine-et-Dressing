<script setup>
import { onMounted, ref } from 'vue'
import { UserPlus, UserCheck } from 'lucide-vue-next'
import { useCommandeStore } from '../stores/commandeStore'
import ClientModal from '../components/ClientModal.vue'
import PanneauSelector from '../components/PanneauSelector.vue'
import MeubleBuilder from '../components/MeubleBuilder.vue'
import PanierSidebar from '../components/PanierSidebar.vue'

const store = useCommandeStore()
const clientModalOpen = ref(false)
const actionError = ref('')

onMounted(() => {
  if (!store.matieres.length) {
    store.initCatalogues()
  }
})

async function handleSelectClient(client) {
  actionError.value = ''
  try {
    await store.selectOrCreateClient(client)
  } catch (e) {
    actionError.value = e.message
  }
}

async function handleAddMeuble(payload) {
  actionError.value = ''
  await store.addMeubleToPanier(payload)
}

async function handleValider({ resolve, reject }) {
  try {
    const cmd = await store.validerBonDeCommande()
    resolve(cmd)
  } catch (e) {
    reject(e)
  }
}
</script>

<template>
  <div>
    <div v-if="store.error || actionError" class="alert alert-error">
      {{ store.error || actionError }}
    </div>

    <div class="dashboard-grid">
      <div>
        <!-- ÉTAPE 1 : Client obligatoire avant d'ajouter un meuble -->
        <div class="card">
          <div class="card-header" style="margin-bottom: 0; border-bottom: none; padding-bottom: 0">
            <div>
              <h2 class="step-title">
                <span class="step-num" :class="{ done: !!store.activeClient }">1</span>
                <UserCheck v-if="store.activeClient" :size="19" />
                <UserPlus v-else :size="19" />
                Dossier Client
              </h2>
              <p v-if="store.activeClient" class="muted" style="margin: 0.35rem 0 0">
                Client actif :
                <strong>
                  {{ store.activeClient.nom }} {{ store.activeClient.prenom_ou_raison }}
                </strong>
                · {{ store.activeClient.telephone }}
                <template v-if="store.activeClient.adresse">
                  · {{ store.activeClient.adresse }}
                </template>
              </p>
              <p v-else class="muted" style="margin: 0.35rem 0 0">
                Ajoutez d’abord le nom et les coordonnées du client avant de configurer les meubles.
              </p>
            </div>

            <button
              type="button"
              class="btn"
              :class="store.activeClient ? 'btn-dark' : 'btn-primary'"
              @click="clientModalOpen = true"
            >
              <UserPlus :size="18" />
              {{ store.activeClient ? 'Changer / Nouveau Client' : 'Ajouter un Client' }}
            </button>
          </div>
        </div>

        <!-- ÉTAPE 2 : Choix du panneau (2500mm / 2800mm) -->
        <PanneauSelector
          v-model="store.selectedMatiereId"
          :matieres="store.matieres"
          :disabled="!store.activeClient"
        />

        <!-- ÉTAPE 3 & 4 : Configuration Meuble, Charnières & Façade synchronisée -->
        <MeubleBuilder
          :matiere="store.selectedMatiere"
          :charnieres="store.charnieres"
          :coulisses="store.coulisses"
          :facades="store.facades"
          :marge-commande="store.activeCommande?.marge_commerciale_pct ?? store.societe?.marge_defaut_pct ?? 35"
          :mode-client-masque="store.modeClientMasque"
          :disabled="!store.activeClient"
          @toggle-mode-client="store.modeClientMasque = !store.modeClientMasque"
          @add-to-panier="handleAddMeuble"
        />
      </div>

      <!-- ÉTAPE 5 & 6 : Panier & Bon de Commande PDFMake -->
      <PanierSidebar
        :commande="store.activeCommande"
        :societe="store.societe"
        :mode-client-masque="store.modeClientMasque"
        @update-qty="({ id, quantite }) => store.updateLigneQty(id, quantite)"
        @remove-ligne="(id) => store.removeLigne(id)"
        @update-meta="(meta) => store.updateCommandeMeta(meta)"
        @valider="handleValider"
        @nouveau-panier="store.startNewPanierForSameClient()"
      />
    </div>

    <ClientModal
      :open="clientModalOpen"
      :clients="store.clients"
      @close="clientModalOpen = false"
      @selected="handleSelectClient"
    />
  </div>
</template>
