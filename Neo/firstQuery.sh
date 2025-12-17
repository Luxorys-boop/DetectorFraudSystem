#!/bin/bash

# Démarrage de Neo4j...
echo "Démarrage de Neo4j..."
/opt/neo4j/bin/neo4j start

# Attente du démarrage
echo "Attente du démarrage de Neo4j..."
sleep 5

# Changement du mot de passe à la première connexion
echo "Changement du mot de passe..."
curl -X POST http://localhost:7474/db/neo4j/access/bolt/ \
  -H "Authorization: Basic $(echo -n 'neo4j:neo4j' | base64)" \
  -H "Content-Type: application/json" \
  -d '{"password": "neo4j123"}'

echo "Mot de passe changé avec succès"