<script setup>
import { reactive, ref, watch } from 'vue'
import { UserPlus, Search, X, Check } from 'lucide-vue-next'
import { api } from '../api/client'

const props = defineProps({
  open: Boolean,
  clients: { type: Array, default: () => [] },
})
const emit = defineEmits(['close', 'selected'])

const tab = ref('new')
const search = ref('')
const filteredClients = ref([])
const saving = ref(false)
const err = ref('')

const form = reactive({
  nom: '',
  prenom_ou_raison: '',
  telephone: '',
  adresse: '',
  cin_ou_mf: '',
  email: '',
  notes: '',
})

watch(
  () => [props.open, props.clients, search.value],
  () => {
    const q = search.value.trim().toLowerCase()
    filteredClients.value = (props.clients || []).filter((c) => {
      if (!q) return true
      return (
        c.nom.toLowerCase().includes(q) ||
        (c.prenom_ou_raison || '').toLowerCase().includes(q) ||
        (c.telephone || '').toLowerCase().includes(q) ||
        (c.cin_ou_mf || '').toLowerCase().includes(q)
      )
    })
  },
  { immediate: true }
)

async function submitNewClient() {
  err.value = ''
  if (!form.nom.trim() || !form.telephone.trim()) {
    err.value = 'Le nom et le téléphone du client sont obligatoires.'
    return
  }
  saving.value = true
  try {
    const created = await api.createClient({ ...form })
    Object.assign(form, {
      nom: '',
      prenom_ou_raison: '',
      telephone: '',
      adresse: '',
      cin_ou_mf: '',
      email: '',
      notes: '',
    })
    emit('selected', created)
    emit('close')
  } catch (e) {
    err.value = e.message
  } finally {
    saving.value = false
  }
}

function chooseExisting(client) {
  emit('selected', client)
  emit('close')
}
</script>

<template>
  <div v-if="open" class="modal-backdrop" @click.self="emit('close')">
    <div class="modal-panel">
      <div class="card-header" style="margin-bottom: 0.75rem">
        <h3 class="step-title">
          <UserPlus :size="20" />
          Dossier Client
        </h3>
        <button class="btn" type="button" @click="emit('close')">
          <X :size="18" />
        </button>
      </div>

      <div style="display: flex; gap: 0.5rem; margin-bottom: 1rem">
        <button
          type="button"
          class="btn"
          :class="{ 'btn-primary': tab === 'new' }"
          @click="tab = 'new'"
        >
          <UserPlus :size="16" /> Nouveau Client
        </button>
        <button
          type="button"
          class="btn"
          :class="{ 'btn-primary': tab === 'existing' }"
          @click="tab = 'existing'"
        >
          <Search :size="16" /> Client Existant ({{ clients.length }})
        </button>
      </div>

      <div v-if="err" class="alert alert-error">{{ err }}</div>

      <form v-if="tab === 'new'" @submit.prevent="submitNewClient">
        <div class="form-grid">
          <div class="field">
            <label>Nom / Société *</label>
            <input v-model="form.nom" class="input" placeholder="Ex: Ben Ali" required />
          </div>
          <div class="field">
            <label>Prénom / Raison sociale</label>
            <input
              v-model="form.prenom_ou_raison"
              class="input"
              placeholder="Ex: Mohamed ou SARL..."
            />
          </div>
          <div class="field">
            <label>Téléphone *</label>
            <input
              v-model="form.telephone"
              class="input"
              placeholder="Ex: +216 98 123 456"
              required
            />
          </div>
          <div class="field">
            <label>CIN ou Matricule Fiscal (MF)</label>
            <input
              v-model="form.cin_ou_mf"
              class="input"
              placeholder="CIN ou MF si professionnel"
            />
          </div>
        </div>

        <div class="form-grid" style="margin-top: 0.85rem">
          <div class="field">
            <label>Adresse complète</label>
            <input
              v-model="form.adresse"
              class="input"
              placeholder="Ex: Hammamet, Nabeul..."
            />
          </div>
          <div class="field">
            <label>Email</label>
            <input v-model="form.email" type="email" class="input" placeholder="client@email.tn" />
          </div>
        </div>

        <div class="field" style="margin-top: 0.85rem">
          <label>Notes projet</label>
          <textarea
            v-model="form.notes"
            class="textarea"
            rows="2"
            placeholder="Cuisine ou dressing, remarques chantier..."
          ></textarea>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 0.6rem; margin-top: 1rem">
          <button type="button" class="btn" @click="emit('close')">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">
            <Check :size="17" />
            {{ saving ? 'Enregistrement...' : 'Enregistrer et ouvrir le devis' }}
          </button>
        </div>
      </form>

      <div v-else>
        <div class="field" style="margin-bottom: 0.75rem">
          <input
            v-model="search"
            class="input"
            placeholder="Rechercher par nom, téléphone, CIN ou MF..."
          />
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.5rem; max-height: 360px; overflow-y: auto">
          <button
            v-for="c in filteredClients"
            :key="c.id"
            type="button"
            class="panneau-card"
            style="display: flex; justify-content: space-between; align-items: center"
            @click="chooseExisting(c)"
          >
            <div>
              <strong>{{ c.nom }} {{ c.prenom_ou_raison }}</strong>
              <div class="muted">{{ c.telephone }} · {{ c.adresse || 'Adresse non renseignée' }}</div>
            </div>
            <span class="pill accent">Choisir</span>
          </button>
          <p v-if="!filteredClients.length" class="muted">Aucun client trouvé.</p>
        </div>
      </div>
    </div>
  </div>
</template>
