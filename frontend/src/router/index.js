import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import CatalogueView from '../views/CatalogueView.vue'
import CommandesView from '../views/CommandesView.vue'
import ParametresView from '../views/ParametresView.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'dashboard', component: DashboardView },
    { path: '/catalogue', name: 'catalogue', component: CatalogueView },
    { path: '/commandes', name: 'commandes', component: CommandesView },
    { path: '/parametres', name: 'parametres', component: ParametresView },
  ],
})
