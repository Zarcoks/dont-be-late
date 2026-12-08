## Cahier de labo

### Séance du 03/09/2026

- Brainstorming sur l'idée
- Rédaction du cahier des charges
- Cadrage

### Séance du 11/09/2026

**Deraina :**

- Formation Django
- Mise en place du Gantt

**Basma :**

- Formation Django
- Création du repo GitHub

**Victor :**

- Analyse de l'API RATP
- Rédaction des fonctionnalités possibles

### Séance du 16/09/2026

- Finalisation du Gantt
- Étude de faisabilité
- Création du modèle de données de base

### Séance du 24/09/2026

**Victor :**
- Signup et login utilisateur suivant le modèle de Django

### Séance du 01/10/2026

**Deraina :**
Etude des données de sorties de l'API Prim et formation celery
https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html

**Victor :**
- Début de l'implémentation de l'import calendriers (reste à faire import des évènements)

**Basma :**
J'ai commencé à rédiger (ce que j'ai fait les séances précédentes et ce que les autres avaient fait) et déposé en format Word le cahier de labo sur repo GitHub.

### Séance du 08/10/2026

**Deraina :**
Reformalisation des fonctionnalités attendus dans le cahier des charges

**Victor :**
- Implémentation des Locations. Grace à elles l'import des évènements pourra etre faite.

**Basma :**
Recherche sur comment fonctionne une API et quelle API je peux utiliser pour la météo

### Séance du 15/10/2026 et week-ends

**Deraina :**
Début d'implémentation du worker celery pour récupérer les données de retard

**Victor :**
- Construction des pages HTML / CSS pour l'import du calendrier et du location. 
- J'ai enlevé le système qui forcait l'utilisateur à renseigner son lieu de vie parce que c'était trop complexe par rapport au temps qu'il nous reste.
- Au final j'ai commencé un plus gros refactor pour simplifier l'app au maximum au vu du peu de temps qu'il reste

**Basma :**
Révision du code python ça fait un petit bout de temps que je n’en ai pas fait (4-5 mois) j'ai aussi tendance à ne pas bien me rappeler de la grammaire (dsy)

### 24/10/2026

**Basma :**
Recherche et creation des regles meteo (fiche exel)

### Séance du 04/11/2026 et week-ends
**Victor :**
- Formulaire du Locations

**Deraina :**
Etant en cours d'implementation du worker 1, on s'est finalement rendu compte qu'il n'avait pas de réel utilité en tant que tel car lorsque notre worker préviendra d'un retard il sera déjà forcément trop tard.
Modif : 
On va d'abord faire le worker 2 qui s'active la veille et qui va se baser sur les travaux ou les perturbations qui concernent toute la ligne (les travaux qui sont spécifiques ne sont pas encore pris en compte)
On ne prend pas encore les severité bloquant pour les arrêts non desservis.
On fera l'implem de la fonction regex pour récupérer le temps exact après
(?P<nb_heure>\d+)\s*h\w*\s*\w*\s*(?P<nb_minutes>\d+)\s*min\w*

**Basma :**
J’ai lu ce que les autres avaient fait surtout models.py, C'est à dire la base de données.
Pourquoi, après y avoir réfléchir quand on cherche la météo d'une adresse ça correspond à la météo du département qui puisait plusieurs utilisateurs peuvent avoir le même département.
Il est donc plus efficace de stocker la valeur de la météo du département plutôt que de faire une demande à chaque fois.
Début de création du modèle Meteo dans models.py

### Séance du 05/11/2026
**Victor :**
- Formulaire de création de trajets / lignes
- On est parti pour enregistrer les données de la RATP sur l'id des lignes et des arrets pour pouvoir faire des selects
à l'utilisateur utilisable. 
- J'ai pu finir les views ou presque, il faut faire les templates du formulaire.

**Basma :**
J'ai terminé de créer le modèle météo (après avoir debugger quelque soucis de grammaire) et de l’ajouter dans admin (en local)

### 06/11/2026
**Basma :**
J'ai push, j'ai eu quelques conflits car ma version n'était plus à jour donc J'ai dans un dossier nouveau récupérer la nouvelle version et rajouter les modifications que j'ai faites

### 12/11/2026

**Deraina :**
Le worker 1 est peut-être finalement utile pour indiquer à l'utilisateur d'emprunter un autre trajet s'il s'avère qu'elle a eu des perturbations juste avant son départ car il est possible que le trafic ne soit pas encore réellement rétabli. 
TODO : terminer le worker 1 puis le 2 car ils se complètent
Ex :
Départ prévu à 8h avec la D et je me réveille à 7h pour me préparer.
L'application me signale une perturbation à 7h30 et me dit que le trafic ne se rétablira qu'à 8h30.
Je peux adapter mon départ pour emprunter le bus de 7h45 pour arriver à l'heure sans prendre la D.

### Weekend du 17/11/2026
**Victor :**
- Possibilité d'assigner des locations aux events

### Séance du 25/11/2026
**Victor :**
- Script pour importer les données de routes et stops depuis IDFM
- Tout ce qui est trips, le new trip fonctionne, il reste l'ajout des différentes correspondances sur les trajets

### Séance du 27/11/2026
**Victor :**
- Amélioration script import de données RATP
- Ajout formulaire pour déclarer des transfers
- Boutons delete fonctionnels

### Séance du 27/11/2026
**Deraina :**
J'ai testé le début du worker 1 qui regarde les perturbations de la veille avec le mock de calendrier de Victor et mon mock de perturbations. 
Les début du worker me semble fonctionnel. Il reste à check les perturbations qui affectent le trajet de l'utilisateur et de connaitre le temps de marge à prendre avec la fonction estimate_delay 

Remarque (à confirmer avec Victor): Pour l'instant notre modèle fait que le trajet est relié à l'utilisateur et non à un événement ce qui peut limiter l

Pour la suite du worker, l'idée est de récuperer les lignes dans le trajet de user. Ensuite on récupère toutes les perturbations. On regarde parmi les perturbations s'il y en a qui touchent les lignes du trajet et on récupère uniquement ces perturbations. On vérifie au préalable si elles touchent bien les lignes au moment du départ (ex : des travaux peuvent être relevés mais prévus que la semaine pro). 

### 02/12/2026
**Deraina :**
La fonction pour calculer l'heure du départ est fonctionnelle et visible sur admin (test à partir du mock). Il faudra juste que je me penche sur la récupération du vrai délai dans le prochain commit à partir du regex
J'ai rajouté le champ duration temporairement dans le model Trip (qui sera à remplacer par BestChoiceTrip d'après nos échanegs avec Victor) pour pouvoir avoir un affichage de l'horaire de départ estimé de l'utilisateur en fonction de son temps de trajet et du délai estimé

### Séance du 5/12/2026
**Victor :**
- Mise en marche du default location du formulaire, avec fonctionnalité qui retient quand on modifie un event à la main, et met à jour les locations des events si la default location change
- BestTripAdvice, qui va chercher dans l'API idfm les données du meilleur trajet et les rend exploitable en python via le modele
- Cablage de bestTripAdvice sur la page d'accueil
- Migration vers postgres + docker compose 

### 07/12/2026
**Deraina :**
-cablage disruption
-correction de meteo pour que ce soit exploitable avec l'ORM
-Mise en place de get_weather_label() à partir des données d'api meteo https://open-meteo.com/en/docs/meteofrance-api 
Liste des labels présentés : 
{
	0: "Clear sky",
	1: "Mainly clear",
	2: "Partly cloudy",
	3: "Overcast",
	45: "Fog",
	48: "Depositing rime fog",
	51: "Light drizzle",
	53: "Moderate drizzle",
	55: "Dense drizzle",
	56: "Light freezing drizzle",
	57: "Dense freezing drizzle",
	61: "Slight rain",
	63: "Moderate rain",
	65: "Heavy rain",
	66: "Light freezing rain",
	67: "Heavy freezing rain",
	71: "Slight snowfall",
	73: "Moderate snowfall",
	75: "Heavy snowfall",
	77: "Snow grains",
	80: "Slight rain showers",
	81: "Moderate rain showers",
	82: "Violent rain showers",
	85: "Slight snow showers",
	86: "Heavy snow showers",
	95: "Thunderstorm",
	96: "Thunderstorm with slight hail",
	97: "Heavy thunderstorm",
	99: "Thunderstorm with heavy hail"
}

J'ai changé les règles pour ne récupérer que les cas qui pourraient nous causer du retard à savoir le brouillard, les tempêtes, la pluie intense,la neige, et les canicules (qui se calculent à travers la température).
Pour l'instant les règles de délais dans la météo se basent sur notre expérience personnel en terme de sévérité mais pourra être affinées par des études statistiques en feature



### Séance du 8/12/2026
**Victor :**
- J'ai regardé le code de mes camarades, j'ai vu que la partie dashboard n'avait pas été faite sur ce que j'avais en tete (la logique est dans le worker alors)
qu'on devrait en mettre une partie sur la vue et le model)
- J'ai enlevé tout le code qui nous servait plus
- J'ai réparé le logout qui ne marchait plus.

### 25/11/2026 au 08/12/2026
**Basma :**
Je n'ai pas mis à jour le cahier de labo à chaque séance pendant cette période, j'ai oublié de le faire au fur et à mesure. Voici ce que j'ai fait :
- J'ai rédigé rules_weather.py et delay_calculator.py (__init__.py aussi, mais il est vide)
- J'ai commencé celui de l'API, mais j'ai réalisé que l'API n'était pas officielle, donc j'ai d'abord créé un fichier qui simule la météo, weather_simulator.py
- J'ai terminé de rédiger le checker et la tâche (weather_checker.py, tasks.py)
- J'ai essayé de pousser, mais ma version n'était pas à jour, donc j'ai push sur la branche meteo et Deraina a fait le merge
- Les derniers jours : travail sur les slides de la soutenance et révisions
