<script setup>
import { computed, ref } from 'vue'
import { Search, ChevronDown } from 'lucide-vue-next'
import { formatTND } from '../utils/formatters'

const props = defineProps({
  items: { type: Array, default: () => [] },
  modelValue: { type: Number, default: null },
  label: { type: String, default: 'Charnière (Recherche par nom, REF ou Code Promodar)' },
})

const emit = defineEmits(['update:modelValue'])

const query = ref('')
const dropdownOpen = ref(false)

const selectedItem = computed(() =>
  props.items.find((i) => i.id === props.modelValue) || null
)

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return props.items
  return props.items.filter(
    (item) =>
      item.designation.toLowerCase().includes(q) ||
      (item.ref || '').toLowerCase().includes(q) ||
      (item.code_promodar || '').toLowerCase().includes(q)
  )
})

function choose(item) {
  emit('update:modelValue', item.id)
  query.value = ''
  dropdownOpen.value = false
}
</script>

<template>
  <div class="field" style="position: relative">
    <label>{{ label }}</label>
    <div style="position: relative; display: flex; gap: 0.4rem">
      <div style="position: relative; flex: 1">
        <Search
          :size="16"
          style="position: absolute; left: 10px; top: 50%; transform: translateY(-50%); color: var(--muted)"
        />
        <input
          v-model="query"
          class="input"
          style="padding-left: 2rem; padding-right: 2.2rem"
          :placeholder="
            selectedItem
              ? `${selectedItem.designation} (${selectedItem.ref || '—'})`
              : 'Tapez nom, REF (ex: 71B3590) ou Code Promodar...'
          "
          @focus="dropdownOpen = true"
        />
        <button
          type="button"
          style="
            position: absolute;
            right: 6px;
            top: 50%;
            transform: translateY(-50%);
            border: none;
            background: transparent;
            cursor: pointer;
            padding: 4px;
            color: var(--muted);
          "
          @click="dropdownOpen = !dropdownOpen"
        >
          <ChevronDown :size="18" />
        </button>
      </div>
    </div>

    <div
      v-if="selectedItem && !dropdownOpen"
      class="muted"
      style="display: flex; justify-content: space-between; font-size: 0.78rem"
    >
      <span>
        Sélection : <strong>{{ selectedItem.designation }}</strong>
        <template v-if="selectedItem.ref"> · REF {{ selectedItem.ref }}</template>
        <template v-if="selectedItem.code_promodar"> · Promodar {{ selectedItem.code_promodar }}</template>
      </span>
      <strong>{{ formatTND(selectedItem.prix_ht_tnd) }}</strong>
    </div>

    <div
      v-if="dropdownOpen"
      style="
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        z-index: 40;
        background: #fff;
        border: 1px solid var(--border);
        border-radius: 10px;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.14);
        max-height: 260px;
        overflow-y: auto;
        margin-top: 4px;
      "
    >
      <div
        style="
          padding: 0.4rem 0.75rem;
          background: var(--surface-soft);
          border-bottom: 1px solid var(--border);
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 0.76rem;
        "
      >
        <span>{{ filtered.length }} résultat(s)</span>
        <button
          type="button"
          style="border: none; background: transparent; color: var(--accent-dark); cursor: pointer; font-weight: 600"
          @click="dropdownOpen = false"
        >
          Fermer
        </button>
      </div>

      <button
        v-for="item in filtered"
        :key="item.id"
        type="button"
        style="
          width: 100%;
          text-align: left;
          padding: 0.55rem 0.75rem;
          border: none;
          border-bottom: 1px solid #f2ede5;
          background: transparent;
          cursor: pointer;
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 0.5rem;
        "
        @click="choose(item)"
      >
        <div>
          <div style="font-weight: 600; font-size: 0.88rem">{{ item.designation }}</div>
          <div class="muted" style="font-size: 0.76rem">
            REF : {{ item.ref || '—' }} · Promodar : {{ item.code_promodar || '—' }}
          </div>
        </div>
        <span class="pill accent">{{ formatTND(item.prix_ht_tnd) }}</span>
      </button>

      <div v-if="!filtered.length" class="muted" style="padding: 0.85rem; text-align: center">
        Aucun article correspondant.
      </div>
    </div>
  </div>
</template>
