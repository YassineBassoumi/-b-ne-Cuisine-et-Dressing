<script setup>
import { LayoutDashboard, Database, FileText, Settings } from 'lucide-vue-next'
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand">
        <div class="brand-badge">ÉB</div>
        <div>
          <div class="brand-title">Ébène Cuisine et Dressing</div>
          <div class="brand-sub">Univers Crème · Tour Bleue, Hammamet</div>
        </div>
      </div>

      <nav class="nav-links">
        <router-link to="/" class="nav-btn">
          <LayoutDashboard :size="17" /> Calculateur &amp; Devis
        </router-link>
        <router-link to="/catalogue" class="nav-btn">
          <Database :size="17" /> Catalogue &amp; Stock
        </router-link>
        <router-link to="/commandes" class="nav-btn">
          <FileText :size="17" /> Bons de Commande
        </router-link>
        <router-link to="/parametres" class="nav-btn">
          <Settings :size="17" /> Société
        </router-link>
      </nav>
    </header>

    <main class="main-container">
      <router-view />
    </main>
  </div>
</template>
