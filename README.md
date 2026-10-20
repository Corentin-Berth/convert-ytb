# YouTube Downloader Pro

A desktop application for downloading videos and playlists as MP3 audio or MP4 video.

## The easiest option: download the application

Open the repository's **Releases** page and download `YouTubeDownloaderPro.exe`. The executable includes Python, the required dependencies, the application images, and FFmpeg, so Python does not need to be installed on your computer.

If no release is available yet, the repository owner must publish one. The GitHub Actions workflow automatically attaches the executable to each release. Builds from the main branch are also available as downloadable artifacts in the **Actions** tab.

## Run the downloaded source code

1. Install Python 3.10 or newer.
2. Download the repository using **Code → Download ZIP**, then extract the ZIP file.
3. Open the extracted project folder.
4. Double-click **`dev-run.bat`** to start the application. This is the first file to run when using the source code. It creates an isolated Python environment and installs the required dependencies automatically the first time.

You can also install the dependencies and start the application manually:

```powershell
py -m pip install -r requirements.txt
py main.py
```

FFmpeg is included in `bin/` for audio conversion and video processing. Download history is saved in the current user's application data folder.

## Build the Windows application

Run **`Launch-me.bat`** on a Windows computer with Python installed. It installs the build tools, creates `dist/YouTubeDownloaderPro.exe` with the custom application icon and FFmpeg included, and adds a shortcut to the Desktop. Temporary build files are stored outside OneDrive to avoid file locks during PyInstaller cleanup.

`dev-run.bat` starts the source code; `Launch-me.bat` builds the standalone executable. Most users should download the executable from **Releases** instead of building it themselves. The GitHub Actions workflow builds an executable whenever changes are pushed to `main`, can also be started manually from **Actions**, and attaches the `.exe` to releases. The build includes the images, application icon, and FFmpeg.

Please ensure that your downloads comply with the terms of service of the relevant platforms and applicable copyright laws.
