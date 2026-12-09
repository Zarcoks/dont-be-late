# Don't be late

Application web Django qui calcule automatiquement l'heure de départ pour le premier événement du lendemain en Île-de-France, en croisant l'emploi du temps (`.ics`), l'itinéraire optimal et les perturbations d'Île-de-France Mobilités (API PRIM) ainsi que les prévisions météo (Open-Meteo / Météo-France).

---

## Prérequis

- **Docker** et **Docker Compose** (recommandé pour lancer toute la stack).
- Une clé d'API **PRIM Île-de-France Mobilités** (gratuite sur https://prim.iledefrance-mobilites.fr/, accès aux API *Calculateur Navitia v2* et *Disruptions bulk v2*).
- *(Optionnel, pour le développement hors Docker)* : Python 3.13+ et [`uv`](https://docs.astral.sh/uv/).

---

## Lancer le projet (Docker Compose)

1. **Cloner le dépôt** :
   ```bash
   git clone https://github.com/Zarcoks/dont-be-late.git
   cd dont-be-late
   ```

2. **Configurer les variables d'environnement** :
   ```bash
   cp .env.example .env
   ```
   Ouvrir `.env` et renseigner sa clé PRIM sur la ligne `IDFM_API_KEY` :
   ```env
   IDFM_API_KEY=votre-cle-api-prim
   ```
   *(Les autres valeurs par défaut de `.env.example` fonctionnent directement avec Docker Compose.)*

3. **Démarrer tous les services** (PostgreSQL, Redis, Django/Gunicorn, Celery Worker + Beat, Caddy) :
   ```bash
   docker compose up -d --build
   ```
   Au démarrage, `entrypoint.sh` attend PostgreSQL, applique automatiquement les migrations, crée le compte administrateur par défaut et collecte les fichiers statiques servis par Caddy.

4. **Accéder à l'application** :
   - Application web : http://localhost:8080
   - Interface d'administration : http://localhost:8080/admin/
   - Healthcheck HTTP : http://localhost:8080/health/ *(renvoie `200 ok`)*
   - **Compte administrateur créé automatiquement** : `admin` / `projetinfo1A`

Pour arrêter la stack :
```bash
docker compose down
```

---

## Lancer en développement local (avec `uv`)

Si `uv` n'est pas installé :
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

1. Démarrer uniquement PostgreSQL et Redis :
   ```bash
   docker compose up -d db redis
   ```
2. Installer les dépendances, appliquer les migrations et lancer Django :
   ```bash
   uv sync
   uv run manage.py migrate
   uv run manage.py runserver
   ```
3. *(Optionnel)* Lancer Celery (worker + scheduler Beat) dans un second terminal :
   ```bash
   uv run celery -A core worker -B -l info
   ```

---

## Tester l'application étape par étape

1. **Se connecter** sur http://localhost:8080/login/ avec le compte `admin` / `projetinfo1A` (ou créer un compte sur `/signup/`).
2. **Enregistrer ses lieux** sur http://localhost:8080/events/ (panneau *Locations*) :
   - Ajouter une adresse de départ en Île-de-France en cochant **Default location**.
   - Ajouter au moins un lieu de destination (ex. `9 rue Charles Fourier, 91000 Évry`). Les coordonnées GPS sont géocodées automatiquement via Nominatim.
3. **Importer un calendrier `.ics`** sur http://localhost:8080/events/calendar/ :
   - Coller l'URL d'un flux `.ics` contenant au moins un événement prévu **demain** et sélectionner le lieu par défaut du calendrier.
   - L'import se lance immédiatement (chaque événement peut ensuite être rattaché manuellement à un autre lieu depuis `/events/`).
4. **Lancer le calcul du trajet et de la météo** :
   - Celery Beat exécute automatiquement les 3 tâches (`sync_calendars`, `build_trips`, `check_tomorrow_weather`).
   - Pour les déclencher immédiatement à la main :
     ```bash
     docker compose exec django-web python manage.py sync
     docker compose exec django-web python manage.py trips
     docker compose exec django-web python manage.py meteo
     ```
     *(ou `uv run manage.py sync` / `trips` / `meteo` en local)*
5. **Consulter le tableau de bord** sur http://localhost:8080/ :
   - Affiche l'heure de départ conseillée (`Tomorrow, leave at`), l'itinéraire détaillé (`Advised route`), les causes de perturbations IDFM et météo sur deux lignes distinctes, et le détail du calcul (`trip duration + disruptions + weather + marge`).

## Roadmap

### Fait
- [x] Authentification (`/signup/`, `/login/`, `/logout/`) et contrôle d'accès sur les pages.
- [x] Import et synchronisation périodique de calendriers `.ics` (ajouts, modifications, suppressions sans doublons via `UID`).
- [x] Gestion des lieux avec géocodage automatique (Nominatim) et lieu de départ par défaut.
- [x] Calcul automatique du meilleur itinéraire pour le premier événement du lendemain (IDFM Navitia) et détection des perturbations trafic (IDFM Disruptions v2).
- [x] Prévisions météo horaires par département mises en cache dans PostgreSQL (Open-Meteo) et calcul de retard par sévérité (`LOW` / `MEDIUM` / `HIGH`).
- [x] Tableau de bord (`/`) combinant temps de trajet, perturbations IDFM, météo et marge de sécurité.
- [x] Administration Django pour tous les modèles (`/admin/`), compte `admin` / `projetinfo1A` créé automatiquement, endpoint `/health/` et page d'erreur `404` personnalisée.
- [x] Déploiement complet via Docker Compose (PostgreSQL, Redis, Gunicorn, Celery, Caddy sur le port `8080`).

### À faire
- [ ] Worker temps réel quelques heures avant le départ (vérification toutes les 5 min le jour J et recalcul d'itinéraire en cas d'incident imprévu).
- [ ] Calibrage statistique des marges de retard à partir des historiques de ponctualité IDFM / SNCF / RATP.
- [ ] Notifications / intégration en application mobile de réveil.
