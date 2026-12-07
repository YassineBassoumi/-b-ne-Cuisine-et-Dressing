const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  })
  if (!res.ok) {
    let detail = `Erreur HTTP ${res.status}`
    try {
      const data = await res.json()
      if (data?.detail) {
        detail = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail)
      }
    } catch {
      // ignore json parse error
    }
    throw new Error(detail)
  }
  return res.json()
}

export const api = {
  // Paramètres société
  getParametresSociete: () => request('/parametres-societe'),
  updateParametresSociete: (payload) =>
    request('/parametres-societe', { method: 'PUT', body: JSON.stringify(payload) }),

  // Clients
  listClients: (q = '') => request(`/clients?q=${encodeURIComponent(q)}`),
  createClient: (payload) =>
    request('/clients', { method: 'POST', body: JSON.stringify(payload) }),
  updateClient: (id, payload) =>
    request(`/clients/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),

  // Matière (Panneaux)
  listMatiere: (onlyActive = true) => request(`/matiere?only_active=${onlyActive}`),
  createMatiere: (payload) =>
    request('/matiere', { method: 'POST', body: JSON.stringify(payload) }),
  updateMatiere: (id, payload) =>
    request(`/matiere/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),

  // Quincaillerie
  listQuincaillerie: ({ categorie = '', q = '', onlyActive = true } = {}) => {
    const params = new URLSearchParams()
    if (categorie) params.set('categorie', categorie)
    if (q) params.set('q', q)
    params.set('only_active', String(onlyActive))
    return request(`/quincaillerie?${params.toString()}`)
  },
  createQuincaillerie: (payload) =>
    request('/quincaillerie', { method: 'POST', body: JSON.stringify(payload) }),
  updateQuincaillerie: (id, payload) =>
    request(`/quincaillerie/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),

  // Façades & Couleurs
  listFacades: (onlyActive = true) => request(`/facades?only_active=${onlyActive}`),
  createFacade: (payload) =>
    request('/facades', { method: 'POST', body: JSON.stringify(payload) }),
  updateFacade: (id, payload) =>
    request(`/facades/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  listCouleursByFacade: (facadeId) => request(`/facades/${facadeId}/couleurs`),
  createCouleurFacade: (payload) =>
    request('/facades/couleurs', { method: 'POST', body: JSON.stringify(payload) }),

  // Calcul & Commandes
  calculerMeuble: (payload) =>
    request('/calculer', { method: 'POST', body: JSON.stringify(payload) }),
  listCommandes: () => request('/commandes'),
  getCommande: (id) => request(`/commandes/${id}`),
  createCommande: (payload) =>
    request('/commandes', { method: 'POST', body: JSON.stringify(payload) }),
  updateCommandeMeta: (id, payload) =>
    request(`/commandes/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  addMeubleLigne: (commandeId, payload) =>
    request(`/commandes/${commandeId}/lignes`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  updateLigneQuantite: (commandeId, ligneId, quantite) =>
    request(`/commandes/${commandeId}/lignes/${ligneId}/quantite?quantite=${quantite}`, {
      method: 'PATCH',
    }),
  removeMeubleLigne: (commandeId, ligneId) =>
    request(`/commandes/${commandeId}/lignes/${ligneId}`, { method: 'DELETE' }),
  validerCommande: (commandeId) =>
    request(`/commandes/${commandeId}/valider`, { method: 'POST' }),
}
