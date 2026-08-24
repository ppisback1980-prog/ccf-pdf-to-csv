# Convertisseur PDF de Relevé Bancaire CCF en CSV

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)]()

## 📖 Description

Ce script Python est conçu pour automatiser la conversion des fichiers PDF de relevés bancaires émis par la banque CCF vers un format CSV structuré et facilement utilisable dans des outils d'analyse de données comme Excel, Google Sheets ou Pandas.

Il traite spécifiquement le format de PDF des relevés de compte de cette institution financière pour en extraire les transactions de manière fiable.

## ⚙️ Prérequis
Assurez-vous d'avoir Python 3.8+ installé. Les dépendances nécessaires sont listées dans `requirements.txt`.

## 🚀 Commande d'Installation et d'Utilisation

1. **Cloner le dépôt:** (Si ce n'est pas déjà fait)
   `git clone <URL_DU_DEPOT>`
2. **Installer les dépendances:**
   Dans le terminal, dans le répertoire source :
   `pip install -r requirements.txt`
3. **Exécuter le convertisseur:**
   Placez votre fichier PDF de relevé (`releve.pdf`) dans le même répertoire que ce script et exécutez :
   `python releve_pdf_to_csv/releve_pdf_to_csv.py -input releve.pdf -output donnees_ccf.csv`

### Notes importantes:
* Veuillez vérifier les conventions de nommage de vos fichiers PDF et CSV.
* Des améliorations peuvent être apportées pour supporter d'autres formats bancaires à l'avenir.

## 🤝 Contribution

Ce projet est open-source ! Les contributions sont les bienvenues : ajout de support pour d'autres banques, optimisation des performances ou correction de bugs. Merci de consulter le fichier `CONTRIBUTING.md` (s'il en est créé) et de soumettre une *Pull Request*.

## 📜 Licence
Ce projet est distribué sous licence MIT. Voir le fichier [LICENSE](./LICENSE) pour plus d'informations.
