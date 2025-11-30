# init-mongo.js - Script d'initialisation MongoDB
db = db.getSiblingDB('domaine_bini');

// Créer les collections
db.createCollection('users');
db.createCollection('sites');
db.createCollection('reservations');
db.createCollection('clients');
db.createCollection('activities');
db.createCollection('payments');
db.createCollection('multimedia');
db.createCollection('loyalty');
db.createCollection('notifications');
db.createCollection('incidents');
db.createCollection('creneaux');
db.createCollection('historique_visites');
db.createCollection('factures');
db.createCollection('avis');
db.createCollection('notes_crm');
db.createCollection('promotions');

// Créer les index pour performances
db.users.createIndex({ "email": 1 }, { unique: true });
db.clients.createIndex({ "email": 1 }, { unique: true });
db.reservations.createIndex({ "client_id": 1, "created_at": -1 });
db.reservations.createIndex({ "site_id": 1, "statut": 1 });
db.payments.createIndex({ "reservation_id": 1 });
db.payments.createIndex({ "transaction_id": 1 }, { unique: true });
db.notifications.createIndex({ "destinataire_id": 1, "created_at": -1 });
db.sites.createIndex({ "ville": 1 });
db.creneaux.createIndex({ "site_id": 1, "date": 1 });

// Insérer un utilisateur PDG par défaut (mot de passe: admin123)
db.users.insertOne({
  email: "pdg@domainebini.ci",
  nom: "Bini",
  prenom: "Monsieur",
  telephone: "+2250700000000",
  role: "PDG",
  password: "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyVCzVVZw.1u",
  created_at: new Date(),
  is_active: true
});

print("Base de données Domaine Bini initialisée avec succès!");
