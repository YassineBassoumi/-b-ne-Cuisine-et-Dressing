import { defineStore } from 'pinia'
import { api } from '../api/client'

export const useCommandeStore = defineStore('commande', {
  state: () => ({
    societe: null,
    matieres: [],
    charnieres: [],
    coulisses: [],
    facades: [],
    clients: [],
    activeClient: null,
    selectedMatiereId: null,
    activeCommande: null,
    modeClientMasque: false, // Masque le coût de revient interne quand le client regarde l'écran
    loading: false,
    error: '',
  }),

  getters: {
    selectedMatiere(state) {
      return state.matieres.find((m) => m.id === state.selectedMatiereId) || null
    },
  },

  actions: {
    async initCatalogues() {
      this.loading = true
      this.error = ''
      try {
        const [societe, matieres, charnieres, coulisses, facades, clients] =
          await Promise.all([
            api.getParametresSociete(),
            api.listMatiere(true),
            api.listQuincaillerie({ categorie: 'charniere', onlyActive: true }),
            api.listQuincaillerie({ categorie: 'coulisse', onlyActive: true }),
            api.listFacades(true),
            api.listClients(),
          ])
        this.societe = societe
        this.matieres = matieres
        this.charnieres = charnieres
        this.coulisses = coulisses
        this.facades = facades
        this.clients = clients
      } catch (err) {
        this.error = err.message || 'Impossible de charger les données.'
      } finally {
        this.loading = false
      }
    },

    async selectOrCreateClient(clientObj) {
      this.activeClient = clientObj
      if (!this.clients.some((c) => c.id === clientObj.id)) {
        this.clients.unshift(clientObj)
      }
      // Créer un nouveau panier (brouillon) pour ce client
      this.activeCommande = await api.createCommande({
        client_id: clientObj.id,
      })
    },

    async startNewPanierForSameClient() {
      if (!this.activeClient) return
      this.activeCommande = await api.createCommande({
        client_id: this.activeClient.id,
      })
    },

    async loadExistingCommande(commandeId) {
      const cmd = await api.getCommande(commandeId)
      this.activeClient = cmd.client
      this.activeCommande = cmd
    },

    async addMeubleToPanier(payload) {
      if (!this.activeCommande) {
        throw new Error('Veuillez d’abord sélectionner ou créer un client.')
      }
      this.activeCommande = await api.addMeubleLigne(this.activeCommande.id, payload)
    },

    async updateLigneQty(ligneId, quantite) {
      if (!this.activeCommande) return
      this.activeCommande = await api.updateLigneQuantite(
        this.activeCommande.id,
        ligneId,
        quantite
      )
    },

    async removeLigne(ligneId) {
      if (!this.activeCommande) return
      this.activeCommande = await api.removeMeubleLigne(
        this.activeCommande.id,
        ligneId
      )
    },

    async updateCommandeMeta(meta) {
      if (!this.activeCommande) return
      this.activeCommande = await api.updateCommandeMeta(this.activeCommande.id, meta)
    },

    async validerBonDeCommande() {
      if (!this.activeCommande) return null
      this.activeCommande = await api.validerCommande(this.activeCommande.id)
      return this.activeCommande
    },
  },
})
