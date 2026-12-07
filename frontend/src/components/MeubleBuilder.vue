<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { Ruler, ShoppingCart, Calculator, Eye, EyeOff } from 'lucide-vue-next'
import { api } from '../api/client'
import { formatTND } from '../utils/formatters'
import CharniereSearch from './CharniereSearch.vue'

const props = defineProps({
  matiere: { type: Object, default: null },
  charnieres: { type: Array, default: () => [] },
  coulisses: { type: Array, default: () => [] },
  facades: { type: Array, default: () => [] },
  margeCommande: { type: Number, default: 35 },
  modeClientMasque: Boolean,
  disabled: Boolean,
})

const emit = defineEmits(['add-to-panier', 'toggle-mode-client'])

const form = reactive({
  nom_meuble: 'Meuble Bas Cuisine',
  type_meuble: 'meuble_bas',
  largeur_mm: 600,
  hauteur_mm: 720,
  profondeur_mm: 590,
  qte_tiroirs: 0,
  qte_etageres: 1,
  qte_portes: 1,
  charniere_id: null,
  nb_charnieres: null,
  coulisse_id: null,
  avec_blumotion: false,
  avec_tip_on: false,
  type_facade_id: null,
  couleur_facade_id: null,
  quantite: 1,
})

const preview = ref(null)
const calcError = ref('')
const adding = ref(false)
const showDebit = ref(false)

// Initialiser les sélections par défaut dès que les catalogues arrivent
watch(
  () => [props.charnieres, props.coulisses, props.facades],
  () => {
    if (!form.charniere_id && props.charnieres.length) {
      const preferred =
        props.charnieres.find((c) => c.ref === '71B3590') || props.charnieres[0]
      form.charniere_id = preferred.id
    }
    if (!form.coulisse_id && props.coulisses.length) {
      form.coulisse_id = props.coulisses[0].id
    }
    if (!form.type_facade_id && props.facades.length) {
      form.type_facade_id = props.facades[0].id
    }
  },
  { immediate: true }
)

// Synchronisation en cascade Type de Façade -> Couleurs disponibles
const couleursDisponibles = computed(() => {
  const tf = props.facades.find((f) => f.id === form.type_facade_id)
  return tf ? tf.couleurs || [] : []
})

watch(
  () => form.type_facade_id,
  () => {
    const list = couleursDisponibles.value
    if (!list.some((c) => c.id === form.couleur_facade_id)) {
      form.couleur_facade_id = list.length ? list[0].id : null
    }
  },
  { immediate: true }
)

const selectedCouleurObj = computed(() =>
  couleursDisponibles.value.find((c) => c.id === form.couleur_facade_id) || null
)

// Préréglage rapide selon type de meuble (Cuisine bas, Haut, Dressing)
function applyPreset(preset) {
  if (preset === 'meuble_bas') {
    form.type_meuble = 'meuble_bas'
    form.nom_meuble = 'Meuble Bas Cuisine'
    form.largeur_mm = 600
    form.hauteur_mm = 720
    form.profondeur_mm = 590
    form.qte_etageres = 1
    form.qte_portes = 1
    form.qte_tiroirs = 0
  } else if (preset === 'meuble_haut') {
    form.type_meuble = 'meuble_haut'
    form.nom_meuble = 'Meuble Haut Cuisine'
    form.largeur_mm = 600
    form.hauteur_mm = 700
    form.profondeur_mm = 350
    form.qte_etageres = 2
    form.qte_portes = 1
    form.qte_tiroirs = 0
  } else if (preset === 'dressing') {
    form.type_meuble = 'dressing'
    form.nom_meuble = 'Caisson Dressing'
    form.largeur_mm = 800
    form.hauteur_mm = 2400
    form.profondeur_mm = 600
    form.qte_etageres = 4
    form.qte_portes = 2
    form.qte_tiroirs = 3
  }
}

let debounceTimer = null
watch(
  () => [props.matiere?.id, props.margeCommande, { ...form }],
  () => {
    clearTimeout(debounceTimer)
    if (!props.matiere || props.disabled) {
      preview.value = null
      return
    }
    debounceTimer = setTimeout(async () => {
      calcError.value = ''
      try {
        preview.value = await api.calculerMeuble({
          ...form,
          matiere_id: props.matiere.id,
          marge_commerciale_pct: props.margeCommande,
        })
      } catch (e) {
        calcError.value = e.message
      }
    }, 180)
  },
  { deep: true, immediate: true }
)

async function handleAdd() {
  if (!props.matiere || props.disabled) return
  adding.value = true
  calcError.value = ''
  try {
    await emit('add-to-panier', {
      ...form,
      matiere_id: props.matiere.id,
      marge_commerciale_pct: props.margeCommande,
    })
  } catch (e) {
    calcError.value = e.message
  } finally {
    adding.value = false
  }
}
</script>

<template>
  <div class="card">
    <div class="card-header">
      <h2 class="step-title">
        <span class="step-num" :class="{ done: !disabled && !!matiere }">3</span>
        <Ruler :size="19" />
        Configuration du Meuble, Charnières &amp; Façade
      </h2>

      <div style="display: flex; gap: 0.4rem; flex-wrap: wrap">
        <button type="button" class="btn" style="min-height: 36px" @click="applyPreset('meuble_bas')">
          Meuble Bas (720)
        </button>
        <button type="button" class="btn" style="min-height: 36px" @click="applyPreset('meuble_haut')">
          Meuble Haut (700)
        </button>
        <button type="button" class="btn" style="min-height: 36px" @click="applyPreset('dressing')">
          Dressing (2400)
        </button>
        <button
          type="button"
          class="btn"
          style="min-height: 36px"
          @click="emit('toggle-mode-client')"
          title="Masquer ou afficher les coûts de revient internes devant le client"
        >
          <component :is="modeClientMasque ? EyeOff : Eye" :size="16" />
          {{ modeClientMasque ? 'Mode Client (Coûts masqués)' : 'Mode Atelier' }}
        </button>
      </div>
    </div>

    <div v-if="disabled || !matiere" class="alert alert-info">
      Sélectionnez un client (Étape 1) puis choisissez un panneau (Étape 2) pour configurer votre meuble.
    </div>

    <div :style="disabled || !matiere ? 'opacity:0.55;pointer-events:none' : ''">
      <!-- Mesures du caisson -->
      <div class="form-grid">
        <div class="field">
          <label>Nom du meuble</label>
          <input v-model="form.nom_meuble" class="input" placeholder="Ex: Meuble Bas 600" />
        </div>
        <div class="field">
          <label>Type de caisson</label>
          <select v-model="form.type_meuble" class="select">
            <option value="meuble_bas">Meuble Bas (bandes haut + pieds)</option>
            <option value="meuble_haut">Meuble Haut (caisson fermé + attaches)</option>
            <option value="dressing">Dressing / Placard (caisson fermé)</option>
            <option value="colonne">Colonne (caisson fermé)</option>
          </select>
        </div>
        <div class="field">
          <label>Largeur (mm)</label>
          <input v-model.number="form.largeur_mm" type="number" min="100" max="4000" class="input" />
        </div>
        <div class="field">
          <label>Hauteur / Longueur (mm)</label>
          <input v-model.number="form.hauteur_mm" type="number" min="100" max="4000" class="input" />
        </div>
        <div class="field">
          <label>Profondeur (mm)</label>
          <input v-model.number="form.profondeur_mm" type="number" min="100" max="2000" class="input" />
        </div>
      </div>

      <div class="form-grid" style="margin-top: 0.85rem">
        <div class="field">
          <label>Qté Portes</label>
          <input v-model.number="form.qte_portes" type="number" min="0" max="10" class="input" />
        </div>
        <div class="field">
          <label>Qté Tiroirs</label>
          <input v-model.number="form.qte_tiroirs" type="number" min="0" max="20" class="input" />
        </div>
        <div class="field">
          <label>Qté Étagères</label>
          <input v-model.number="form.qte_etageres" type="number" min="0" max="30" class="input" />
        </div>
        <div class="field">
          <label>Nb Charnières (auto si vide)</label>
          <input
            v-model.number="form.nb_charnieres"
            type="number"
            min="0"
            max="40"
            class="input"
            :placeholder="`Auto (${preview?.nb_charnieres_utilise ?? 2})`"
          />
        </div>
        <div class="field">
          <label>Quantité de ce meuble</label>
          <input v-model.number="form.quantite" type="number" min="1" max="500" class="input" />
        </div>
      </div>

      <div class="divider"></div>

      <!-- Quincaillerie : Charnières & Coulisses -->
      <div class="form-grid">
        <CharniereSearch v-model="form.charniere_id" :items="charnieres" />

        <div class="field" v-if="form.qte_tiroirs > 0">
          <label>Coulisse de tiroir ({{ form.qte_tiroirs }} tiroir(s))</label>
          <select v-model="form.coulisse_id" class="select">
            <option v-for="c in coulisses" :key="c.id" :value="c.id">
              {{ c.designation }} — {{ formatTND(c.prix_ht_tnd) }}
            </option>
          </select>
        </div>

        <div class="field" style="justify-content: center">
          <label>Options mécanismes (Blum)</label>
          <div style="display: flex; gap: 1rem; flex-wrap: wrap; min-height: 44px; align-items: center">
            <label style="display: inline-flex; align-items: center; gap: 0.4rem; cursor: pointer">
              <input v-model="form.avec_blumotion" type="checkbox" /> Blumotion (6.263 TND/u)
            </label>
            <label style="display: inline-flex; align-items: center; gap: 0.4rem; cursor: pointer">
              <input v-model="form.avec_tip_on" type="checkbox" /> Tip-On (3.532 TND)
            </label>
          </div>
        </div>
      </div>

      <div class="divider"></div>

      <!-- Façade synchronisée en cascade + dimensions auto -->
      <div class="form-grid">
        <div class="field">
          <label>1. Type de Façade</label>
          <select v-model="form.type_facade_id" class="select">
            <option :value="null">Sans façade (caisson ouvert)</option>
            <option v-for="f in facades" :key="f.id" :value="f.id">
              {{ f.nom }} ({{ formatTND(f.prix_m2_tnd, 2) }}/m²)
            </option>
          </select>
        </div>

        <div class="field" v-if="form.type_facade_id">
          <label>2. Couleur liée à la façade (synchronisée)</label>
          <div style="display: flex; gap: 0.5rem; align-items: center">
            <span
              v-if="selectedCouleurObj"
              :style="{
                width: '28px',
                height: '28px',
                borderRadius: '6px',
                border: '1px solid #c7bfb4',
                backgroundColor: selectedCouleurObj.code_hex,
                flexShrink: 0,
              }"
            ></span>
            <select v-model="form.couleur_facade_id" class="select">
              <option v-for="c in couleursDisponibles" :key="c.id" :value="c.id">
                {{ c.nom_couleur }}
                {{ c.supplement_prix_m2_tnd > 0 ? `(+${formatTND(c.supplement_prix_m2_tnd, 2)}/m²)` : '' }}
              </option>
            </select>
          </div>
        </div>

        <div class="field" v-if="form.type_facade_id">
          <label>Dimensions Façade (auto depuis le meuble)</label>
          <div class="input" style="display: flex; align-items: center; background: var(--surface-soft)">
            <strong>{{ form.largeur_mm }} × {{ form.hauteur_mm }} mm</strong>
            <span class="muted" style="margin-left: 0.5rem">
              ({{ ((form.largeur_mm * form.hauteur_mm) / 1_000_000).toFixed(3) }} m²)
            </span>
          </div>
        </div>
      </div>

      <!-- Aperçu Calcul Temps Réel -->
      <div v-if="calcError" class="alert alert-error" style="margin-top: 1rem">
        {{ calcError }}
      </div>

      <div
        v-if="preview"
        style="
          margin-top: 1rem;
          padding: 1rem;
          border-radius: 10px;
          background: var(--surface-soft);
          border: 1px solid var(--border);
        "
      >
        <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 1rem">
          <div>
            <div class="muted" style="font-size: 0.8rem">
              Surface caisson majorée : <strong>{{ preview.surface_majoree_m2.toFixed(3) }} m²</strong>
              · Chant : <strong>{{ preview.ml_chant_majore.toFixed(2) }} ml</strong>
              · Panneaux estimés : <strong>{{ preview.panneaux_entiers_estimes }}</strong>
            </div>

            <div
              v-if="!modeClientMasque"
              style="display: flex; flex-wrap: wrap; gap: 0.75rem; margin-top: 0.45rem; font-size: 0.84rem"
            >
              <span>Caisson : <strong>{{ formatTND(preview.cout_caisson_tnd) }}</strong></span>
              <span>Quincaillerie : <strong>{{ formatTND(preview.cout_quincaillerie_tnd) }}</strong></span>
              <span>Façade : <strong>{{ formatTND(preview.cout_facade_tnd) }}</strong></span>
              <span>
                Coût de revient : <strong>{{ formatTND(preview.cout_revient_unitaire_tnd) }}</strong>
              </span>
            </div>
          </div>

          <div style="text-align: right">
            <div class="muted" style="font-size: 0.78rem">
              Prix de vente unitaire HT (marge {{ preview.marge_commerciale_pct }}%)
            </div>
            <div style="font-size: 1.35rem; font-weight: 800; color: var(--accent-dark)">
              {{ formatTND(preview.prix_vente_unitaire_ht_tnd) }}
            </div>
            <div v-if="form.quantite > 1" class="muted">
              Total ×{{ form.quantite }} : <strong>{{ formatTND(preview.total_ligne_ht_tnd) }}</strong>
            </div>
          </div>
        </div>

        <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.75rem; margin-top: 0.9rem">
          <button
            v-if="!modeClientMasque"
            type="button"
            class="btn"
            style="min-height: 38px"
            @click="showDebit = !showDebit"
          >
            <Calculator :size="16" />
            {{ showDebit ? 'Masquer la liste de débit' : 'Voir liste de débit & quincaillerie' }}
          </button>
          <span v-else></span>

          <button
            type="button"
            class="btn btn-primary"
            :disabled="adding"
            @click="handleAdd"
          >
            <ShoppingCart :size="18" />
            {{ adding ? 'Ajout...' : 'Ajouter au panier du client' }}
          </button>
        </div>

        <div v-if="showDebit && !modeClientMasque" class="table-wrap" style="margin-top: 0.85rem">
          <table>
            <thead>
              <tr>
                <th>Pièce débit</th>
                <th class="num">L × l (mm)</th>
                <th class="num">Qté</th>
                <th class="num">Surf. (m²)</th>
                <th class="num">Chant (ml)</th>
                <th class="num">Coût total</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(p, i) in preview.pieces_debit" :key="i">
                <td>{{ p.designation }}</td>
                <td class="num">{{ p.longueur_mm }} × {{ p.largeur_mm }}</td>
                <td class="num">{{ p.quantite }}</td>
                <td class="num">{{ p.surface_m2.toFixed(3) }}</td>
                <td class="num">{{ p.ml_chant.toFixed(3) }}</td>
                <td class="num">{{ formatTND(p.cout_total_tnd) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
