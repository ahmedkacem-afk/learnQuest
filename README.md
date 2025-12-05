# LearnQuest

Plateforme éducative pour enseignants et étudiants avec évaluations QCM et gestion de ressources.

## Démarrage rapide

### 1. Configuration de l'environnement Python

```powershell
# Créer l'environnement virtuel
python -m venv .venv

# Activer l'environnement virtuel
.venv\Scripts\Activate.ps1

# Installer les dépendances
pip install -r requirements.txt
```

### 2. Lancer l'application Flask

```powershell
python app.py
```

L'application sera accessible à `http://localhost:5000`

### 3. Configuration WSL & w3m (Optionnel - pour tester avec navigateur texte)

```powershell
# Installer WSL avec Ubuntu
wsl --install

# Redémarrer votre ordinateur, puis ouvrir WSL et exécuter:
sudo apt update && sudo apt install w3m -y

# Naviguer dans l'application avec w3m
w3m http://localhost:5000
```

## Utilisateurs par défaut

- **Enseignant**: `teacher1` / `hashed_password_here`
- **Étudiant**: `student1` / `hashed_password_here`

## Fonctionnalités

- Gestion de matières (créer, éditer, supprimer)
- Création et réponse aux QCM
- Téléchargement de ressources (PDF, TXT, DOC, PPT, XLS, images)
- Suivi des succès
- HTML sémantique optimisé pour navigateurs texte
