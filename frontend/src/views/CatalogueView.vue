<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Database, Plus, Save } from 'lucide-vue-next'
import { api } from '../api/client'
import { useCommandeStore } from '../stores/commandeStore'
import { formatTND } from '../utils/formatters'

const store = useCommandeStore()
const activeTab = ref('matiere')
const allQuincaillerie = ref([])
const msg = ref('')
const err = ref('')

const newMatiere = reactive({
  type_panneau: 'Stratifié',
  designation: '',
  couleur: '',
  code_decor: '',
  epaisseur_mm: 18,
  longueur_mm: 2500,
  largeur_mm: 1820,
  prix_panneau_tnd: 190,
  prix_rouleau_tnd: 35,
  stock_panneaux: 10,
  est_provisoire: false,
})

const newQuinc = reactive({
  categorie: 'charniere',
  designation: '',
  ref: '',
  code_promodar: '',
  prix_ht_tnd: 0,
  unite: 'pièce',
  est_provisoire: false,
})

const newCouleur = reactive({
  type_facade_id: null,
  nom_couleur: '',
  code_hex: '#E5E0D8',
  code_ref: '',
  supplement_prix_m2_tnd: 0,
})

async function loadAll() {
  await store.initCatalogues()
  allQuincaillerie.value = await api.listQuincaillerie({ onlyActive: true })
  if (!newCouleur.type_facade_id && store.facades.length) {
    newCouleur.type_facade_id = store.facades[0].id
  }
}

onMounted(loadAll)

async function saveMatierePrice(m) {
  msg.value = ''
  err.value = ''
  try {
    await api.updateMatiere(m.id, {
      prix_panneau_tnd: Number(m.prix_panneau_tnd),
      stock_panneaux: Number(m.stock_panneaux),
      est_provisoire: false,
    })
    await loadAll()
    msg.value = `Panneau "${m.designation}" mis à jour.`
  } catch (e) {
    err.value = e.message
  }
}

async function addMatiere() {
  msg.value = ''
  err.value = ''
  try {
    await api.createMatiere({ ...newMatiere })
    newMatiere.designation = ''
    newMatiere.couleur = ''
    newMatiere.code_decor = ''
    await loadAll()
    msg.value = 'Nouveau panneau ajouté au catalogue.'
  } catch (e) {
    err.value = e.message
  }
}

async function saveQuincPrice(q) {
  msg.value = ''
  err.value = ''
  try {
    await api.updateQuincaillerie(q.id, {
      prix_ht_tnd: Number(q.prix_ht_tnd),
      est_provisoire: false,
    })
    await loadAll()
    msg.value = `Article "${q.designation}" mis à jour.`
  } catch (e) {
    err.value = e.message
  }
}

async function addQuinc() {
  msg.value = ''
  err.value = ''
  try {
    await api.createQuincaillerie({ ...newQuinc })
    newQuinc.designation = ''
    newQuinc.ref = ''
    newQuinc.code_promodar = ''
    newQuinc.prix_ht_tnd = 0
    await loadAll()
    msg.value = 'Article de quincaillerie ajouté.'
  } catch (e) {
    err.value = e.message
  }
}

async function saveFacadePrice(f) {
  msg.value = ''
  err.value = ''
  try {
    await api.updateFacade(f.id, {
      prix_m2_tnd: Number(f.prix_m2_tnd),
      est_provisoire: false,
    })
    await loadAll()
    msg.value = `Façade "${f.nom}" mise à jour.`
  } catch (e) {
    err.value = e.message
  }
}

async function addCouleur() {
  msg.value = ''
  err.value = ''
  try {
    await api.createCouleurFacade({ ...newCouleur })
    newCouleur.nom_couleur = ''
    newCouleur.code_ref = ''
    newCouleur.supplement_prix_m2_tnd = 0
    await loadAll()
    msg.value = 'Couleur ajoutée à la façade.'
  } catch (e) {
    err.value = e.message
  }
}
</script>

<template>
  <div class="card">
    <div class="card-header">
      <h1 class="step-title">
        <Database :size="20" />
        Gestion des Bases de Données (Matière, Quincaillerie, Façades)
      </h1>

      <div style="display: flex; gap: 0.45rem; flex-wrap: wrap">
        <button
          type="button"
          class="btn"
          :class="{ 'btn-primary': activeTab === 'matiere' }"
          @click="activeTab = 'matiere'"
        >
          Panneaux (`matiere`)
        </button>
        <button
          type="button"
          class="btn"
          :class="{ 'btn-primary': activeTab === 'quincaillerie' }"
          @click="activeTab = 'quincaillerie'"
        >
          Quincaillerie (`quincaillerie`)
        </button>
        <button
          type="button"
          class="btn"
          :class="{ 'btn-primary': activeTab === 'facades' }"
          @click="activeTab = 'facades'"
        >
          Façades &amp; Couleurs
        </button>
      </div>
    </div>

    <div v-if="msg" class="alert alert-info">{{ msg }}</div>
    <div v-if="err" class="alert alert-error">{{ err }}</div>

    <!-- TAB MATIERE -->
    <div v-if="activeTab === 'matiere'">
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Type</th>
              <th>Désignation</th>
              <th>Couleur</th>
              <th>Dimensions (mm)</th>
              <th class="num">Prix / m²</th>
              <th class="num">Prix panneau (TND)</th>
              <th class="num">Stock</th>
              <th>Statut</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in store.matieres" :key="m.id">
              <td>{{ m.type_panneau }}</td>
              <td><strong>{{ m.designation }}</strong></td>
              <td>{{ m.couleur }}</td>
              <td>{{ m.longueur_mm }} × {{ m.largeur_mm }}</td>
              <td class="num">{{ formatTND(m.prix_m2_tnd, 2) }}</td>
              <td class="num">
                <input
                  v-model.number="m.prix_panneau_tnd"
                  type="number"
                  step="0.5"
                  class="input"
                  style="width: 110px; min-height: 36px; text-align: right"
                />
              </td>
              <td class="num">
                <input
                  v-model.number="m.stock_panneaux"
                  type="number"
                  class="input"
                  style="width: 78px; min-height: 36px; text-align: right"
                />
              </td>
              <td>
                <span class="pill" :class="m.est_provisoire ? 'accent' : 'success'">
                  {{ m.est_provisoire ? 'Provisoire' : 'Validé' }}
                </span>
              </td>
              <td>
                <button type="button" class="btn" style="min-height: 36px" @click="saveMatierePrice(m)">
                  <Save :size="15" /> Enregistrer
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="divider"></div>
      <h3>Ajouter un nouveau panneau</h3>
      <form class="form-grid" @submit.prevent="addMatiere">
        <div class="field">
          <label>Type de panneau</label>
          <input v-model="newMatiere.type_panneau" class="input" required />
        </div>
        <div class="field">
          <label>Désignation</label>
          <input v-model="newMatiere.designation" class="input" placeholder="Ex: Stratifié Gris 2500mm" required />
        </div>
        <div class="field">
          <label>Couleur</label>
          <input v-model="newMatiere.couleur" class="input" placeholder="Ex: Gris Cachemire" required />
        </div>
        <div class="field">
          <label>Longueur (mm)</label>
          <input v-model.number="newMatiere.longueur_mm" type="number" class="input" required />
        </div>
        <div class="field">
          <label>Largeur (mm)</label>
          <input v-model.number="newMatiere.largeur_mm" type="number" class="input" required />
        </div>
        <div class="field">
          <label>Prix panneau (TND)</label>
          <input v-model.number="newMatiere.prix_panneau_tnd" type="number" step="0.5" class="input" required />
        </div>
        <div class="field" style="justify-content: flex-end">
          <button type="submit" class="btn btn-primary">
            <Plus :size="16" /> Ajouter Panneau
          </button>
        </div>
      </form>
    </div>

    <!-- TAB QUINCAILLERIE -->
    <div v-if="activeTab === 'quincaillerie'">
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Catégorie</th>
              <th>Désignation</th>
              <th>REF</th>
              <th>Code Promodar</th>
              <th class="num">Prix HT (TND)</th>
              <th>Statut</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="q in allQuincaillerie" :key="q.id">
              <td><span class="pill">{{ q.categorie }}</span></td>
              <td><strong>{{ q.designation }}</strong></td>
              <td>{{ q.ref || '—' }}</td>
              <td>{{ q.code_promodar || '—' }}</td>
              <td class="num">
                <input
                  v-model.number="q.prix_ht_tnd"
                  type="number"
                  step="0.001"
                  class="input"
                  style="width: 115px; min-height: 36px; text-align: right"
                />
              </td>
              <td>
                <span class="pill" :class="q.est_provisoire ? 'accent' : 'success'">
                  {{ q.est_provisoire ? 'Provisoire' : 'Excel / Validé' }}
                </span>
              </td>
              <td>
                <button type="button" class="btn" style="min-height: 36px" @click="saveQuincPrice(q)">
                  <Save :size="15" /> Enregistrer
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="divider"></div>
      <h3>Ajouter un article de quincaillerie</h3>
      <form class="form-grid" @submit.prevent="addQuinc">
        <div class="field">
          <label>Catégorie</label>
          <select v-model="newQuinc.categorie" class="select">
            <option value="charniere">Charnière</option>
            <option value="coulisse">Coulisse tiroir</option>
            <option value="embase">Embase</option>
            <option value="amortisseur">Amortisseur / Tip-On</option>
            <option value="visserie">Visserie</option>
            <option value="pied">Pied</option>
            <option value="support">Support</option>
          </select>
        </div>
        <div class="field">
          <label>Désignation</label>
          <input v-model="newQuinc.designation" class="input" required />
        </div>
        <div class="field">
          <label>REF</label>
          <input v-model="newQuinc.ref" class="input" />
        </div>
        <div class="field">
          <label>Code Promodar</label>
          <input v-model="newQuinc.code_promodar" class="input" />
        </div>
        <div class="field">
          <label>Prix HT (TND)</label>
          <input v-model.number="newQuinc.prix_ht_tnd" type="number" step="0.001" class="input" required />
        </div>
        <div class="field" style="justify-content: flex-end">
          <button type="submit" class="btn btn-primary">
            <Plus :size="16" /> Ajouter Article
          </button>
        </div>
      </form>
    </div>

    <!-- TAB FACADES & COULEURS -->
    <div v-if="activeTab === 'facades'">
      <div style="display: flex; flex-direction: column; gap: 1rem">
        <div v-for="f in store.facades" :key="f.id" class="card" style="margin: 0; background: var(--surface-soft)">
          <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.75rem">
            <div>
              <strong style="font-size: 1rem">{{ f.nom }}</strong>
              <span class="pill accent" style="margin-left: 0.5rem">
                {{ f.est_provisoire ? 'Tarif provisoire' : 'Validé' }}
              </span>
              <div class="muted">{{ f.description }} · Ép. {{ f.epaisseur_mm }} mm</div>
            </div>
            <div style="display: flex; align-items: center; gap: 0.5rem">
              <label class="muted">Prix / m² (TND) :</label>
              <input
                v-model.number="f.prix_m2_tnd"
                type="number"
                step="0.5"
                class="input"
                style="width: 110px; min-height: 38px; text-align: right"
              />
              <button type="button" class="btn" style="min-height: 38px" @click="saveFacadePrice(f)">
                <Save :size="15" /> Enregistrer
              </button>
            </div>
          </div>

          <div style="display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.75rem">
            <span
              v-for="c in f.couleurs"
              :key="c.id"
              class="pill"
              style="background: #fff; border: 1px solid var(--border)"
            >
              <span
                :style="{
                  width: '14px',
                  height: '14px',
                  borderRadius: '4px',
                  backgroundColor: c.code_hex,
                  border: '1px solid #ccc',
                }"
              ></span>
              {{ c.nom_couleur }}
              <template v-if="c.supplement_prix_m2_tnd > 0">
                (+{{ formatTND(c.supplement_prix_m2_tnd, 2) }}/m²)
              </template>
            </span>
          </div>
        </div>
      </div>

      <div class="divider"></div>
      <h3>Ajouter une couleur liée à un type de façade</h3>
      <form class="form-grid" @submit.prevent="addCouleur">
        <div class="field">
          <label>Type de façade</label>
          <select v-model="newCouleur.type_facade_id" class="select" required>
            <option v-for="f in store.facades" :key="f.id" :value="f.id">{{ f.nom }}</option>
          </select>
        </div>
        <div class="field">
          <label>Nom de la couleur</label>
          <input v-model="newCouleur.nom_couleur" class="input" placeholder="Ex: Beige Crème" required />
        </div>
        <div class="field">
          <label>Couleur visuelle</label>
          <input v-model="newCouleur.code_hex" type="color" class="input" style="padding: 4px" />
        </div>
        <div class="field">
          <label>Supplément / m² (TND)</label>
          <input v-model.number="newCouleur.supplement_prix_m2_tnd" type="number" step="0.5" class="input" />
        </div>
        <div class="field" style="justify-content: flex-end">
          <button type="submit" class="btn btn-primary">
            <Plus :size="16" /> Ajouter Couleur
          </button>
        </div>
      </form>
    </div>
  </div>
</template>
