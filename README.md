# Todo Cloud - Application web avec base de donnees (Docker Compose)

## Objectif
Deployer une application de liste de taches (Flask) avec une base PostgreSQL,
conteneurisees avec Docker Compose, avec persistance des donnees.

## Architecture
- web : application Flask servie par gunicorn (port 5000)
- db : PostgreSQL 16, donnees stockees dans le volume Docker pgdata
- Les deux services partagent le reseau Compose par defaut.
- La configuration passe par des variables d'environnement (.env).

## Installation
1. Installer Docker et Docker Compose.
2. Cloner le depot :
   git clone https://github.com/10Hamzabaccouch/todo-cloud.git
   cd todo-cloud
3. Creer le fichier .env a partir de l'exemple :
   cp .env.example .env
   (puis modifier le mot de passe)

## Lancement
docker compose up -d --build

## Acces
http://IP_DE_LA_VM:5000
(en VirtualBox NAT : redirection du port 5000, puis http://127.0.0.1:5000)

## Test de persistance
1. Ajouter des taches dans l'application.
2. docker compose restart
3. docker compose down puis docker compose up -d
4. Recharger la page : les taches sont conservees (volume pgdata).
Attention : ne pas utiliser "docker compose down -v" (supprime le volume).

## Commandes utiles
docker compose ps
docker compose logs web
docker compose down
