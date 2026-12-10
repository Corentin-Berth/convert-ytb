# Convertisseur YouTube

Une petite application Windows pour enregistrer une vidéo ou une playlist en MP3 ou MP4.

## Télécharger pour Windows

[**Télécharger Convertisseur YouTube**](https://github.com/Corentin-Berth/convert-ytb/releases/download/latest/Convertisseur-YouTube.exe)

Le fichier s’ouvre directement, sans Python ni installation. Il inclut les outils nécessaires aux conversions. Choisissez un dossier de destination au lancement du téléchargement.

Le lien pointe vers le dernier build de `main` et est actualisé automatiquement après chaque mise à jour publiée sur GitHub. Le fichier est actuellement distribué sans signature éditeur ; Windows peut donc afficher son avertissement habituel pour une application téléchargée sur Internet.

## Utiliser le code source

Sur Windows, installez Python 3.10 ou plus récent, téléchargez le dépôt avec **Code → Download ZIP**, puis double-cliquez sur **`dev-run.bat`**. Le script crée un environnement isolé et installe les dépendances au premier lancement.

Ou lancez manuellement :

```powershell
py -m pip install -r requirements.txt
py main.py
```

L’historique reste sur l’ordinateur, dans le dossier de données de l’utilisateur Windows.

## Construire l’application

Lancez **`Launch-me.bat`** sur Windows avec Python installé. Il construit `dist/Convertisseur-YouTube.exe` avec l’icône et FFmpeg, puis crée un raccourci sur le Bureau. Les builds automatiques et les versions publiées sont disponibles dans les onglets **Actions** et **Releases** du dépôt.

Les téléchargements doivent respecter les conditions d’utilisation des plateformes concernées et les lois applicables sur le droit d’auteur.

---

# YouTube Converter

A small Windows app for saving a video or playlist as an MP3 or MP4.

## Download for Windows

[**Download YouTube Converter**](https://github.com/Corentin-Berth/convert-ytb/releases/download/latest/Convertisseur-YouTube.exe)

Open the downloaded file directly. Python and a separate install are not required; the app includes the tools used for conversion. Choose an output folder when you start a download.

The link always points to the latest build of `main` and updates after a new build is published on GitHub. The executable is not code-signed, so Windows may show its usual warning for apps downloaded from the internet.

## Run from source

Install Python 3.10 or newer, download the repository with **Code → Download ZIP**, extract it, and double-click **`dev-run.bat`**. It creates an isolated environment and installs dependencies on first launch.

Or run manually:

```powershell
py -m pip install -r requirements.txt
py main.py
```

Downloads must comply with the terms of service of the relevant platforms and applicable copyright law.
