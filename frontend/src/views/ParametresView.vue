<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Building2, Save } from 'lucide-vue-next'
import { api } from '../api/client'
import { useCommandeStore } from '../stores/commandeStore'

const store = useCommandeStore()
const form = reactive({
  nom_commercial: '',
  raison_sociale: '',
  adresse: '',
  matricule_fiscal: '',
  registre_commerce: '',
  telephone: '',
  email: '',
  tva_pct: 19,
  marge_defaut_pct: 35,
  validite_offre_jours: 15,
  conditions_paiement_defaut: '',
  delai_livraison_defaut: '',
})
const saved = ref(false)
const err = ref('')

onMounted(async () => {
  const data = await api.getParametresSociete()
  Object.assign(form, data)
})

async function save() {
  saved.value = false
  err.value = ''
  try {
    const updated = await api.updateParametresSociete({ ...form })
    store.societe = updated
    saved.value = true
  } catch (e) {
    err.value = e.message
  }
}
</script>

<template>
  <div class="card" style="max-width: 860px; margin: 0 auto">
    <div class="card-header">
      <h1 class="step-title">
        <Building2 :size="20" />
        Paramètres Société &amp; Mentions Légales (Bon de Commande Tunisie)
      </h1>
    </div>

    <div v-if="saved" class="alert alert-info">
      Paramètres légaux enregistrés. Ils apparaîtront immédiatement sur vos prochains Bons de Commande PDF.
    </div>
    <div v-if="err" class="alert alert-error">{{ err }}</div>

    <form @submit.prevent="save">
      <div class="form-grid">
        <div class="field">
          <label>Nom Commercial *</label>
          <input v-model="form.nom_commercial" class="input" required />
        </div>
        <div class="field">
          <label>Raison Sociale *</label>
          <input v-model="form.raison_sociale" class="input" required />
        </div>
        <div class="field">
          <label>Adresse complète *</label>
          <input v-model="form.adresse" class="input" required />
        </div>
        <div class="field">
          <label>Matricule Fiscal (MF) *</label>
          <input v-model="form.matricule_fiscal" class="input" required />
        </div>
        <div class="field">
          <label>Registre de Commerce (RC) *</label>
          <input v-model="form.registre_commerce" class="input" required />
        </div>
        <div class="field">
          <label>Téléphone *</label>
          <input v-model="form.telephone" class="input" required />
        </div>
        <div class="field">
          <label>Email *</label>
          <input v-model="form.email" type="email" class="input" required />
        </div>
        <div class="field">
          <label>TVA standard (%)</label>
          <input v-model.number="form.tva_pct" type="number" step="0.1" class="input" required />
        </div>
        <div class="field">
          <label>Marge commerciale par défaut (%)</label>
          <input v-model.number="form.marge_defaut_pct" type="number" step="0.5" class="input" required />
        </div>
        <div class="field">
          <label>Durée validité offre (jours)</label>
          <input v-model.number="form.validite_offre_jours" type="number" class="input" required />
        </div>
        <div class="field">
          <label>Conditions de paiement par défaut</label>
          <input v-model="form.conditions_paiement_defaut" class="input" required />
        </div>
        <div class="field">
          <label>Délai de livraison par défaut</label>
          <input v-model="form.delai_livraison_defaut" class="input" required />
        </div>
      </div>

      <div style="display: flex; justify-content: flex-end; margin-top: 1.25rem">
        <button type="submit" class="btn btn-primary">
          <Save :size="17" /> Enregistrer les paramètres
        </button>
      </div>
    </form>
  </div>
</template>
