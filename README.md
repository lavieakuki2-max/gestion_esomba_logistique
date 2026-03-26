# Gestion Auto Pro - Wahoo Project

Application de gestion pour professionnels de l'automobile (Vente & Location).

## Fonctionnalités

- **Dashboard** : Vue d'ensemble de l'activité.
- **Parc Auto** : Gestion des stocks de véhicules.
- **Ventes** : Suivi des ventes et facturation.
- **Locations** : Gestion des contrats et retours.
- **Clients** : Base de données clients (CRM).
- **Paramètres** : Configuration et sauvegarde.

## Installation

1.  Installer Python 3.x.
2.  Installer les dépendances :
    ```bash
    pip install -r requirements.txt
    ```

## Lancement

Exécuter le fichier principal :

```bash
python main.py
```

## Structure du Projet

- `modules/` : Contient les différents écrans de l'application.
- `utils/` : Utilitaires (Générateur PDF).
- `assets/` : Images et ressources.
- `wahoo.db` : Base de données SQLite (créée automatiquement).
- `documents/` : Dossier de sortie des factures et contrats PDF.
