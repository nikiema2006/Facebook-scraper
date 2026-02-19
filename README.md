# 🇧🇫 Facebook Prospection Scraper — Burkina Faso

Scraper ultra-optimisé pour collecter les données de boutiques, entreprises et agences
au Burkina Faso via l'API Facebook Graph, en vue de créer des sites web.

---

## 📁 Structure du projet

```
fb_scraper/
├── main.py              ← Scraper principal (lancer ce fichier)
├── report_generator.py  ← Générateur de rapport HTML interactif
├── requirements.txt     ← Dépendances Python
├── output/              ← Résultats générés automatiquement
│   ├── burkina_YYYYMMDD.json     ← Données complètes
│   ├── burkina_YYYYMMDD.csv      ← Export tableur
│   └── rapport_YYYYMMDD.html     ← Rapport visuel interactif
└── scraper.log          ← Logs d'exécution
```

---

## ⚙️ Installation

```bash
pip install requests
```

---

## 🔑 Obtenir un Access Token Facebook

### Option A — Token de test (rapide, 1h)
1. Allez sur https://developers.facebook.com/tools/explorer/
2. Connectez-vous avec votre compte Facebook
3. Cliquez "Générer un token d'accès"
4. Copiez le token

### Option B — Token longue durée (recommandé)
1. Créez une app sur https://developers.facebook.com/
2. Type d'app : **Business**
3. Ajoutez le produit **Facebook Login**
4. Permissions nécessaires :
   - `pages_read_engagement`
   - `pages_read_user_content`
   - `pages_show_list`
   - `read_insights` (optionnel)
5. Générez un **Page Access Token** longue durée (60 jours)

### Convertir en token longue durée
```bash
curl "https://graph.facebook.com/v19.0/oauth/access_token
  ?grant_type=fb_exchange_token
  &client_id={APP_ID}
  &client_secret={APP_SECRET}
  &fb_exchange_token={SHORT_LIVED_TOKEN}"
```

---

## 🚀 Utilisation

### Lancement rapide
```bash
# Définir le token en variable d'environnement
export FB_ACCESS_TOKEN="votre_token_ici"
python main.py
```

### Ou lancement interactif
```bash
python main.py
# → Il vous demandera le token dans le terminal
```

### Personnaliser les catégories
Dans `main.py`, modifiez la liste `BUSINESS_CATEGORIES` :
```python
BUSINESS_CATEGORIES = [
    "Restaurant", "Hôtel", "Boutique", ...
]
```

### Personnaliser les villes
```python
LOCATIONS = [
    "Ouagadougou", "Bobo-Dioulasso", ...
]
```

---

## 📊 Ce qui est collecté pour chaque entreprise

| Catégorie         | Données collectées |
|-------------------|--------------------|
| **Identité**      | Nom, catégorie, description, mission |
| **Contact**       | Téléphone, email, WhatsApp, site web |
| **Localisation**  | Adresse, ville, GPS (lat/lon) |
| **Social**        | Abonnés, likes, check-ins, note, avis |
| **Médias**        | Photo de profil, couverture, galerie (10 photos) |
| **Horaires**      | Jours et heures d'ouverture |
| **Posts**         | 20 derniers posts avec analyse d'engagement |
| **Analyse**       | Engagement moyen, meilleur post, fréquence, hashtags |
| **Score**         | % de complétude du profil (priorisation prospects) |

---

## 📈 Rapport HTML interactif

Le rapport HTML généré inclut :
- 🔍 **Recherche temps réel** (nom, ville, catégorie)
- 🎯 **Filtre "sans site web"** → vos prospects prioritaires
- 📊 **Score de complétude** par couleur (vert/orange/rouge)
- 📸 **Galerie photos** de chaque entreprise
- 📰 **3 derniers posts** avec métriques d'engagement
- 📞 **Liens cliquables** (téléphone, email, WhatsApp, site)

---

## ⚠️ Limites de l'API Facebook

| Limite              | Valeur           |
|---------------------|------------------|
| Requêtes/heure      | ~200 (app standard) |
| Requêtes/heure      | ~600 (app vérifiée) |
| Résultats/recherche | 25 max par appel  |
| Posts récupérables  | Dépend permissions |

Le scraper gère automatiquement :
- ✅ Rate limiting avec pause automatique
- ✅ Retry sur erreur (3 tentatives)
- ✅ Déduplication des pages vues
- ✅ Multi-threading (5 threads parallèles)

---

## 🎯 Stratégie de prospection

### Critères de priorisation (score de complétude)
- 🟢 **≥ 70%** — Profil riche, prospect facile à approcher
- 🟡 **40-69%** — Profil moyen, potentiel à développer
- 🔴 **< 40%** — Profil incomplet, approche plus difficile

### Priorité maximale = `Sans site web + Téléphone + Followers élevés`

Utilisez le filtre HTML : **"Sans site web uniquement 🎯"**
→ Ce sont vos leads les plus chauds pour proposer la création de site.

---

## 📧 Contact & Support
Modifiez ce scraper selon vos besoins business spécifiques.
