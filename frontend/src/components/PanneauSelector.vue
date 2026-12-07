<script setup>
import { computed, ref } from 'vue'
import { Layers, CheckCircle2 } from 'lucide-vue-next'
import { formatTND } from '../utils/formatters'

const props = defineProps({
  matieres: { type: Array, default: () => [] },
  modelValue: { type: Number, default: null },
  disabled: Boolean,
})

const emit = defineEmits(['update:modelValue'])

const formatFilter = ref('all')

const filtered = computed(() => {
  if (formatFilter.value === '2500') {
    return props.matieres.filter((m) => m.longueur_mm <= 2500)
  }
  if (formatFilter.value === '2800') {
    return props.matieres.filter((m) => m.longueur_mm > 2500)
  }
  return props.matieres
})

function selectPanneau(id) {
  if (props.disabled) return
  emit('update:modelValue', id)
}
</script>

<template>
  <div class="card">
    <div class="card-header">
      <h2 class="step-title">
        <span class="step-num" :class="{ done: !!modelValue }">2</span>
        <Layers :size="19" />
        Choix du Panneau Caisson (Matière &amp; Métrage)
      </h2>

      <div style="display: flex; gap: 0.4rem; flex-wrap: wrap">
        <button
          type="button"
          class="btn"
          style="min-height: 36px; padding: 0.3rem 0.7rem"
          :class="{ 'btn-dark': formatFilter === 'all' }"
          @click="formatFilter = 'all'"
        >
          Tous ({{ matieres.length }})
        </button>
        <button
          type="button"
          class="btn"
          style="min-height: 36px; padding: 0.3rem 0.7rem"
          :class="{ 'btn-primary': formatFilter === '2500' }"
          @click="formatFilter = '2500'"
        >
          Format 2500 mm (Économique)
        </button>
        <button
          type="button"
          class="btn"
          style="min-height: 36px; padding: 0.3rem 0.7rem"
          :class="{ 'btn-dark': formatFilter === '2800' }"
          @click="formatFilter = '2800'"
        >
          Format 2800 mm
        </button>
      </div>
    </div>

    <div v-if="disabled" class="alert alert-info">
      Commencez par créer ou sélectionner un client (Étape 1) avant de choisir le panneau.
    </div>

    <div class="panneau-grid" :style="disabled ? 'opacity:0.55;pointer-events:none' : ''">
      <button
        v-for="m in filtered"
        :key="m.id"
        type="button"
        class="panneau-card"
        :class="{ selected: modelValue === m.id }"
        @click="selectPanneau(m.id)"
      >
        <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 0.4rem">
          <span class="pill" :class="m.longueur_mm <= 2500 ? 'success' : ''">
            {{ m.type_panneau }} · {{ m.longueur_mm }}×{{ m.largeur_mm }} mm
          </span>
          <CheckCircle2 v-if="modelValue === m.id" :size="18" color="#b37835" />
        </div>

        <div style="font-weight: 700; margin-top: 0.5rem; font-size: 0.94rem">
          {{ m.designation }}
        </div>
        <div class="muted" style="margin-top: 0.2rem">
          Couleur : <strong>{{ m.couleur }}</strong> · Ép. {{ m.epaisseur_mm }} mm
        </div>

        <div
          style="
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-top: 0.65rem;
            padding-top: 0.55rem;
            border-top: 1px dashed var(--border);
          "
        >
          <span>
            <strong style="font-size: 1rem; color: var(--accent-dark)">
              {{ formatTND(m.prix_m2_tnd, 2) }}/m²
            </strong>
          </span>
          <span class="muted">
            {{ formatTND(m.prix_panneau_tnd, 2) }} / pan. ({{ m.surface_m2.toFixed(2) }} m²)
          </span>
        </div>
      </button>
    </div>
  </div>
</template>
