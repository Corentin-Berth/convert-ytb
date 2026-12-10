"""Convertisseur YouTube — téléchargements audio et vidéo."""

import json
import importlib.util
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from tkinter import filedialog

# A direct launch from an editor must not fail on the first missing package.
# Hand off to the isolated Windows launcher, reusing the selected interpreter.
missing_packages = [name for name in ("customtkinter", "yt_dlp", "PIL") if importlib.util.find_spec(name) is None]
launcher = Path(__file__).resolve().with_name("dev-run.bat")
if missing_packages and sys.platform.startswith("win") and launcher.exists():
    launch_env = os.environ.copy()
    launch_env["APP_PYTHON"] = sys.executable
    subprocess.Popen(["cmd", "/c", "start", "", str(launcher)], cwd=str(launcher.parent), env=launch_env)
    print("Préparation de l’application dans son environnement isolé…")
    raise SystemExit(0)

import customtkinter as ctk
import yt_dlp
from PIL import Image


APP_TITLE = "Convertisseur YouTube"
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
DATA_DIR = Path(os.getenv("APPDATA", Path.home())) / "YouTubeDownloaderPro"
DATA_DIR.mkdir(parents=True, exist_ok=True)
HISTORY_FILE = DATA_DIR / "history.json"
# A small, warm coral accent keeps the app recognisable without turning every
# surface into a saturated brand colour.
THEMES = {
    "Dark": {"window": "#111416", "card": "#191e20", "surface": "#22292b", "input": "#14191a",
             "border": "#30393a", "text": "#f4f2ee", "muted": "#a2aaa7", "accent": "#f06a5e",
             "accent_hover": "#dc584d", "soft": "#293133", "soft_hover": "#354143", "accent_text": "#ffaaa1",
             "track": "#30393a", "danger": "#4b3032", "danger_hover": "#634043"},
    "Light": {"window": "#f3f1ed", "card": "#fffefa", "surface": "#f7f5f0", "input": "#fffefa",
              "border": "#e5e0d8", "text": "#242827", "muted": "#717975", "accent": "#df554b",
              "accent_hover": "#c9473e", "soft": "#efede7", "soft_hover": "#e5e1d8", "accent_text": "#bd4840",
              "track": "#e5e0d8", "danger": "#fae9e7", "danger_hover": "#f2d8d5"},
}
active_palette = THEMES["Dark"]
theme_targets = []

LANGUAGES = {
    "fr": {
        "app_name": "Convertisseur YouTube",
        "subtitle": "Du lien au fichier, en quelques clics.", "url": "https://www.youtube.com/watch?v=…",
        "brand": "YOUTUBE  ·  AUDIO & VIDÉO", "source": "COLLE TON LIEN", "format": "CHOISIS LE FORMAT",
        "mp3_hint": "MP3 · audio uniquement", "mp4_hint": "MP4 · vidéo et audio",
        "paste": "Coller", "options": "RÈGLE LA QUALITÉ", "audio": "Qualité audio",
        "video": "Qualité vidéo", "batch_format": "Format pour la liste", "playlist": "Télécharger la playlist entière",
        "raw": "Conserver aussi le fichier source", "mp3": "MP3", "mp4": "MP4",
        "start": "Télécharger", "batch": "Liste de liens (.txt)", "folder": "Dossier",
        "progress": "EN ATTENTE DU LIEN", "log": "DERNIÈRE ACTIVITÉ", "history": "Historique",
        "clear": "Vider", "success": "Téléchargement terminé", "success_info": "Ton fichier est prêt dans le dossier choisi.",
        "error_url": "Colle un lien YouTube valide pour commencer.", "error_batch": "Le fichier ne contient aucun lien exploitable.",
        "error": "Le téléchargement a échoué", "choose_folder": "Choisis le dossier de destination",
        "choose_batch": "Choisis un fichier texte avec un lien par ligne", "done": "Terminé",
        "downloading": "Téléchargement", "converting": "Conversion en cours…", "preparing": "Préparation…",
        "batch_done": "Téléchargements terminés", "empty_history": "Aucun téléchargement pour le moment.",
        "open": "Ouvrir le fichier", "theme_dark": "Sombre", "theme_light": "Clair",
        "bad_link": "Lien ignoré", "history_cleared": "Historique vidé.", "paste_error": "Impossible de lire le presse-papiers."
    },
    "en": {
        "app_name": "YouTube Converter",
        "subtitle": "From link to file, in a few clicks.", "url": "https://www.youtube.com/watch?v=…",
        "brand": "YOUTUBE  ·  AUDIO & VIDEO", "source": "PASTE YOUR LINK", "format": "CHOOSE A FORMAT",
        "mp3_hint": "MP3 · audio only", "mp4_hint": "MP4 · video and audio",
        "paste": "Paste", "options": "SET THE QUALITY", "audio": "Audio quality",
        "video": "Video quality", "batch_format": "Batch format", "playlist": "Download the full playlist", "raw": "Keep the source file too",
        "mp3": "MP3", "mp4": "MP4", "start": "Download", "batch": "Link list (.txt)", "folder": "Folder",
        "progress": "WAITING FOR A LINK", "log": "LATEST ACTIVITY", "history": "History", "clear": "Clear",
        "success": "Download complete", "success_info": "Your file is ready in the selected folder.",
        "error_url": "Paste a valid link before starting the download.", "error_batch": "The file contains no usable links.",
        "error": "Download failed", "choose_folder": "Choose destination folder", "choose_batch": "Choose a text file with one link per line",
        "done": "Done", "downloading": "Downloading", "converting": "Converting…", "preparing": "Preparing…",
        "batch_done": "Downloads complete", "empty_history": "No downloads yet.", "open": "Open file",
        "theme_dark": "Dark", "theme_light": "Light", "bad_link": "Skipped link", "history_cleared": "History cleared.",
        "paste_error": "Could not read the clipboard."
    }
}
current_lang = "fr"
busy = False
last_folder = None
log_box = None
history_window = None


def themed(widget, **colors):
    theme_targets.append((widget, colors))
    try:
        widget.configure(**{key: active_palette.get(token, token) for key, token in colors.items()})
    except Exception:
        pass
    return widget


def apply_theme(mode):
    global active_palette
    mode = "Light" if mode == "Light" else "Dark"
    active_palette = THEMES[mode]
    ctk.set_appearance_mode(mode)
    root.configure(fg_color=active_palette["window"])
    remaining = []
    for widget, colors in theme_targets:
        try:
            widget.configure(**{key: active_palette.get(token, token) for key, token in colors.items()})
            remaining.append((widget, colors))
        except Exception:
            pass
    theme_targets[:] = remaining
    theme_button.configure(text="☀" if mode == "Dark" else "☾")


def tr(key):
    return LANGUAGES[current_lang][key]


def asset(name):
    return BASE_DIR / "src" / name


def load_image(name, size):
    try:
        path = asset(name)
        if path.exists():
            dark_path = path.with_name(f"{path.stem}_dark{path.suffix}")
            light_image = Image.open(path)
            dark_image = Image.open(dark_path) if dark_path.exists() else light_image
            return ctk.CTkImage(light_image=light_image, dark_image=dark_image, size=size)
    except Exception:
        pass
    return None


def ui(callback, *args):
    try:
        root.after(0, lambda: callback(*args))
    except Exception:
        pass


def log(message, tag="INFO"):
    line = f"{time.strftime('%H:%M:%S')}  {message}"
    def append():
        if log_box is None:
            return
        log_box.configure(state="normal")
        log_box.insert("end", line + "\n")
        log_box.see("end")
        log_box.configure(state="disabled")
    ui(append)


def read_history():
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def add_history(title, url, path):
    items = read_history()
    items.insert(0, {"title": title or "Sans titre", "url": url, "file": str(path or ""),
                     "date": time.strftime("%d/%m/%Y %H:%M")})
    HISTORY_FILE.write_text(json.dumps(items[:100], ensure_ascii=False, indent=2), encoding="utf-8")
    ui(refresh_history)


def set_status(text, fraction=None):
    def update():
        status_label.configure(text=text.upper())
        if fraction is not None:
            progress.set(max(0, min(1, fraction)))
    ui(update)


def progress_hook(data):
    if data.get("status") == "downloading":
        total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
        downloaded = data.get("downloaded_bytes", 0)
        pct = downloaded / total if total else None
        if pct is not None:
            set_status(f"{tr('downloading')} · {pct:.0%}", pct)
        else:
            set_status(tr("downloading"))
    elif data.get("status") == "finished":
        set_status(tr("converting"), 1)


def open_path(path):
    if not path or not Path(path).exists():
        return
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception as exc:
        log(f"Ouverture impossible : {exc}", "WARN")


def output_for(info, folder, mode):
    title = (info or {}).get("title") or ""
    safe_title = re.sub(r'[\\/*?:"<>|]', "_", title).strip().rstrip(".")
    ext = "mp3" if mode == "mp3" else "mp4"
    candidates = list(Path(folder).glob(safe_title + ".*")) if safe_title else []
    return next((str(p) for p in candidates if p.suffix.lower() == "." + ext),
                str(Path(folder) / f"{safe_title}.{ext}") if safe_title else "")


def download_one(url, folder, mode, audio_kbps, video_height, playlist_mode, keep_raw):
    if playlist_mode:
        template = str(Path(folder) / "%(playlist_title)s" / "%(playlist_index)03d - %(title)s.%(ext)s")
    else:
        template = str(Path(folder) / "%(title)s.%(ext)s")
    ffmpeg_dir = BASE_DIR / "bin"
    opts = {
        "outtmpl": template, "progress_hooks": [progress_hook], "noplaylist": not playlist_mode,
        "retries": 5, "fragment_retries": 5, "socket_timeout": 30, "quiet": True,
        "no_warnings": True, "windowsfilenames": True, "trim_file_name": 180,
        "keepvideo": keep_raw,
    }
    if ffmpeg_dir.exists():
        opts["ffmpeg_location"] = str(ffmpeg_dir)
    if mode == "mp3":
        opts.update(format="bestaudio/best", postprocessors=[{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": str(audio_kbps)}])
    else:
        opts.update(format=f"bestvideo[height<={video_height}][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                    merge_output_format="mp4", postprocessors=[{"key": "FFmpegVideoRemuxer", "preferedformat": "mp4"}])
    with yt_dlp.YoutubeDL(opts) as downloader:
        info = downloader.extract_info(url, download=True)
    entries = (info or {}).get("entries")
    if entries:
        count = 0
        for entry in entries:
            if not entry:
                continue
            entry_url = entry.get("webpage_url") or entry.get("original_url") or url
            add_history(entry.get("title"), entry_url, output_for(entry, folder, mode))
            count += 1
        return count
    add_history((info or {}).get("title"), url, output_for(info, folder, mode))
    return 1


def finish_download(error=None, completed=0):
    global busy
    busy = False
    start_button.configure(state="normal")
    batch_button.configure(state="normal")
    if error:
        set_status(tr("error"), 0)
        log(f"{tr('error')} : {error}", "ERROR")
        popup(tr("error"), str(error), "error")
        return
    set_status(f"{tr('done')} · {completed}", 1)
    log(f"{tr('done')} · {completed}")
    popup(tr("success"), tr("success_info"), "success")


def popup(title, message, kind="info"):
    win = ctk.CTkToplevel(root)
    win.title(title)
    win.geometry("390x190")
    win.resizable(False, False)
    win.transient(root)
    win.grab_set()
    if kind == "success":
        success_image = load_image("app_logo.png", (54, 54))
        if success_image:
            win.success_image = success_image
            ctk.CTkLabel(win, image=success_image, text="").pack(pady=(18, 3))
        else:
            ctk.CTkLabel(win, text="✓", text_color="#34d399", font=("Segoe UI", 30)).pack(pady=(22, 4))
    else:
        ctk.CTkLabel(win, text="!", text_color="#fb7185", font=("Segoe UI", 30, "bold")).pack(pady=(22, 4))
    ctk.CTkLabel(win, text=message, wraplength=330, font=("Segoe UI", 13)).pack(padx=24, pady=8)
    themed(win, fg_color="window")
    ok_button = ctk.CTkButton(win, text="OK", width=110, fg_color=active_palette["accent"],
                              hover_color=active_palette["accent_hover"], command=win.destroy)
    themed(ok_button, fg_color="accent", hover_color="accent_hover", text_color="#ffffff")
    ok_button.pack(pady=12)


def default_download_folder():
    """Return Windows' configured Downloads folder, including localized locations."""
    if sys.platform.startswith("win"):
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as key:
                value = winreg.QueryValueEx(key, "{374DE290-123F-4565-9164-39C4925E467B}")[0]
            folder = Path(os.path.expandvars(value))
            if folder.is_dir():
                return folder
        except (OSError, ImportError):
            pass
    for name in ("Downloads", "Téléchargements"):
        folder = Path.home() / name
        if folder.is_dir():
            return folder
    return Path.home() / "Downloads"


def begin_download(mode, urls=None):
    global busy, last_folder
    if busy:
        return
    if urls is None:
        url = url_entry.get().strip()
        if not url:
            popup(tr("error"), tr("error_url"), "error")
            return
        urls = [url]
    folder = filedialog.askdirectory(title=tr("choose_folder"), initialdir=last_folder or str(default_download_folder()))
    if not folder:
        return
    last_folder = folder
    busy = True
    start_button.configure(state="disabled")
    batch_button.configure(state="disabled")
    progress.set(0)
    log(f"{len(urls)} lien(s) · {mode.upper()} · {folder}")
    set_status(tr("preparing"), 0)
    audio_kbps = audio_quality.get().split()[0]
    height = video_quality.get().rstrip("p")
    playlist_mode, keep_raw = playlist_var.get(), keep_raw_var.get()

    def worker():
        completed = 0
        try:
            for index, link in enumerate(urls, 1):
                set_status(f"{tr('downloading')} · {index}/{len(urls)}")
                completed += download_one(link, folder, mode, audio_kbps, height, playlist_mode, keep_raw)
            ui(finish_download, None, completed)
        except Exception as exc:
            ui(finish_download, exc, completed)
    threading.Thread(target=worker, daemon=True).start()


def start_batch():
    path = filedialog.askopenfilename(title=tr("choose_batch"), filetypes=[("Fichiers texte", "*.txt"), ("Tous les fichiers", "*.*")])
    if not path:
        return
    try:
        with open(path, encoding="utf-8-sig") as source:
            urls = [line.strip() for line in source if line.strip() and not line.lstrip().startswith("#")]
    except OSError as exc:
        popup(tr("error"), str(exc), "error")
        return
    if not urls:
        popup(tr("error"), tr("error_batch"), "error")
        return
    begin_download(batch_mode.get(), urls)


def paste_url():
    try:
        value = root.clipboard_get()
    except Exception:
        popup(tr("error"), tr("paste_error"), "error")
        return
    url_entry.delete(0, "end")
    url_entry.insert(0, value.strip())


def toggle_theme():
    mode = "Light" if ctk.get_appearance_mode() == "Dark" else "Dark"
    apply_theme(mode)


def set_download_mode(value):
    download_mode.set(value)
    batch_mode.set(value.lower())
    mode_name = "MP3" if value == "MP3" else "MP4"
    start_button.configure(text=f"{tr('start')}  ·  {mode_name}")
    format_hint.configure(text=tr("mp3_hint" if mode_name == "MP3" else "mp4_hint"))
    if mode_name == "MP3":
        audio_label.grid()
        audio_menu.grid()
        video_label.grid_remove()
        video_menu.grid_remove()
    else:
        audio_label.grid_remove()
        audio_menu.grid_remove()
        video_label.grid()
        video_menu.grid()


def start_selected_download():
    begin_download(download_mode.get().lower())


def change_language(lang):
    global current_lang
    current_lang = lang
    root.title(tr("app_name"))
    app_heading.configure(text=tr("app_name"))
    brand.configure(text=tr("brand"))
    subtitle.configure(text=tr("subtitle"))
    url_entry.configure(placeholder_text=tr("url"))
    source_title.configure(text=tr("source"))
    paste_button.configure(text=tr("paste"))
    options_title.configure(text=tr("options"))
    format_title.configure(text=tr("format"))
    format_hint.configure(text=tr("mp3_hint" if download_mode.get() == "MP3" else "mp4_hint"))
    audio_label.configure(text=tr("audio"))
    video_label.configure(text=tr("video"))
    playlist_check.configure(text=tr("playlist"))
    raw_check.configure(text=tr("raw"))
    start_button.configure(text=f"{tr('start')}  ·  {download_mode.get()}")
    batch_button.configure(text=tr("batch"))
    folder_button.configure(text=tr("folder"))
    log_title.configure(text=tr("log"))
    history_button.configure(text=tr("history"))
    clear_button.configure(text=tr("clear"))


def refresh_history():
    if history_window is None or not history_window.winfo_exists():
        return
    history_box.configure(state="normal")
    history_box.delete("1.0", "end")
    entries = read_history()
    if not entries:
        history_box.insert("end", tr("empty_history"))
    for entry in entries:
        history_box.insert("end", f"{entry.get('date', '')}  ·  {entry.get('title', '')}\n{entry.get('file', '')}\n{entry.get('url', '')}\n\n")
    history_box.configure(state="disabled")


def show_history():
    global history_window, history_box
    history_window = ctk.CTkToplevel(root)
    history_window.title(tr("history"))
    history_window.geometry("680x500")
    history_window.transient(root)
    history_box = ctk.CTkTextbox(history_window, font=("Segoe UI", 12), corner_radius=14)
    themed(history_box, fg_color="input", text_color="text")
    history_box.pack(fill="both", expand=True, padx=18, pady=18)
    row = ctk.CTkFrame(history_window, fg_color="transparent")
    row.pack(pady=(0, 16))
    open_button = ctk.CTkButton(row, text=tr("open"), command=lambda: open_path(last_folder),
                                fg_color=active_palette["soft"], hover_color=active_palette["soft_hover"])
    themed(open_button, fg_color="soft", hover_color="soft_hover", text_color="text")
    open_button.pack(side="left", padx=6)
    clear_history_button = ctk.CTkButton(row, text=tr("clear"), fg_color=active_palette["danger"],
                                        hover_color=active_palette["danger_hover"], command=clear_history)
    themed(clear_history_button, fg_color="danger", hover_color="danger_hover", text_color="text")
    clear_history_button.pack(side="left", padx=6)
    refresh_history()


def clear_history():
    HISTORY_FILE.write_text("[]", encoding="utf-8")
    refresh_history()
    log(tr("history_cleared"))


def choose_or_open_folder():
    global last_folder
    if last_folder and Path(last_folder).exists():
        open_path(last_folder)
        return
    folder = filedialog.askdirectory(title=tr("choose_folder"), initialdir=str(default_download_folder()))
    if folder:
        last_folder = folder
        open_path(folder)


ctk.set_default_color_theme("blue")
ctk.set_appearance_mode("Dark")
root = ctk.CTk()
root.title(APP_TITLE)
root.geometry("1000x800")
root.minsize(860, 720)
root.configure(fg_color=active_palette["window"])
try:
    root.iconbitmap(str(BASE_DIR / "icon.ico"))
except Exception:
    pass

outer = ctk.CTkFrame(root, fg_color="transparent")
outer.pack(fill="both", expand=True, padx=40, pady=32)
header = ctk.CTkFrame(outer, fg_color="transparent")
header.pack(fill="x", pady=(0, 28))
logo = load_image("app_logo.png", (54, 54))
if logo:
    ctk.CTkLabel(header, image=logo, text="").pack(side="left", padx=(0, 15))
heading = ctk.CTkFrame(header, fg_color="transparent")
heading.pack(side="left", anchor="w")
brand = ctk.CTkLabel(heading, text=tr("brand"), font=("Segoe UI", 10, "bold"))
brand.pack(anchor="w")
themed(brand, text_color="accent_text")
app_heading = ctk.CTkLabel(heading, text=tr("app_name"), font=("Segoe UI", 27, "bold"))
app_heading.pack(anchor="w", pady=(1, 0))
themed(app_heading, text_color="text")
subtitle = ctk.CTkLabel(heading, text=tr("subtitle"), font=("Segoe UI", 12))
subtitle.pack(anchor="w", pady=(3, 0))
themed(subtitle, text_color="muted")

header_controls = ctk.CTkFrame(header, fg_color="transparent")
header_controls.pack(side="right", anchor="n")
theme_button = ctk.CTkButton(header_controls, text="☀", width=40, height=36, corner_radius=11, command=toggle_theme,
                             font=("Segoe UI", 16), fg_color=active_palette["surface"], hover_color=active_palette["soft_hover"])
themed(theme_button, fg_color="surface", hover_color="soft_hover", text_color="text")
theme_button.pack(side="left", padx=(0, 8))
language_menu = ctk.CTkOptionMenu(header_controls, values=["fr", "en"], command=change_language, width=68, height=36,
                                  fg_color=active_palette["surface"], button_color=active_palette["soft"],
                                  button_hover_color=active_palette["soft_hover"], text_color=active_palette["text"])
themed(language_menu, fg_color="surface", button_color="soft", button_hover_color="soft_hover", text_color="text")
language_menu.pack(side="left", padx=(0, 8))
history_icon = load_image("history.png", (17, 17))
history_button = ctk.CTkButton(header_controls, text=tr("history"), image=history_icon, compound="left", width=112, height=36,
                               corner_radius=11, command=show_history, fg_color=active_palette["surface"], hover_color=active_palette["soft_hover"])
themed(history_button, fg_color="surface", hover_color="soft_hover", text_color="text")
history_button.pack(side="left")

card = ctk.CTkFrame(outer, corner_radius=20, fg_color=active_palette["card"], border_width=1, border_color=active_palette["border"])
themed(card, fg_color="card", border_color="border")
card.pack(fill="both", expand=True)
card_inner = ctk.CTkFrame(card, fg_color="transparent")
card_inner.pack(fill="both", expand=True, padx=34, pady=30)

source_title = ctk.CTkLabel(card_inner, text=tr("source"), font=("Segoe UI", 10, "bold"))
source_title.pack(anchor="w", pady=(0, 10))
themed(source_title, text_color="accent_text")
url_row = ctk.CTkFrame(card_inner, fg_color="transparent")
url_row.pack(fill="x")
url_entry = ctk.CTkEntry(url_row, height=56, corner_radius=12, border_width=1,
                         border_color=active_palette["border"], fg_color=active_palette["input"],
                         text_color=active_palette["text"], placeholder_text=tr("url"), font=("Segoe UI", 13))
themed(url_entry, border_color="border", fg_color="input", text_color="text", placeholder_text_color="muted")
url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
paste_icon = load_image("paste.png", (18, 18))
paste_button = ctk.CTkButton(url_row, text=tr("paste"), image=paste_icon, compound="left", width=106, height=56,
                             corner_radius=12, command=paste_url, fg_color=active_palette["soft"], hover_color=active_palette["soft_hover"])
themed(paste_button, fg_color="soft", hover_color="soft_hover", text_color="text")
paste_button.pack(side="right")

format_title = ctk.CTkLabel(card_inner, text=tr("format"), font=("Segoe UI", 10, "bold"))
format_title.pack(anchor="w", pady=(26, 11))
themed(format_title, text_color="accent_text")
download_mode = ctk.StringVar(value="MP3")
batch_mode = ctk.StringVar(value="mp3")
format_selector = ctk.CTkSegmentedButton(card_inner, values=[tr("mp3"), tr("mp4")], variable=download_mode,
                                         command=set_download_mode, height=46, corner_radius=11,
                                         selected_color=active_palette["accent"], selected_hover_color=active_palette["accent_hover"],
                                         unselected_color=active_palette["surface"], unselected_hover_color=active_palette["soft_hover"],
                                         text_color=active_palette["muted"])
themed(format_selector, selected_color="accent", selected_hover_color="accent_hover", unselected_color="surface",
       unselected_hover_color="soft_hover", text_color="text")
format_selector.pack(anchor="w", fill="x")
format_hint = ctk.CTkLabel(card_inner, text=tr("mp3_hint"), font=("Segoe UI", 11))
themed(format_hint, text_color="muted")
format_hint.pack(anchor="w", pady=(7, 0))

options_title = ctk.CTkLabel(card_inner, text=tr("options"), font=("Segoe UI", 10, "bold"))
options_title.pack(anchor="w", pady=(18, 11))
themed(options_title, text_color="accent_text")
options = ctk.CTkFrame(card_inner, corner_radius=14, fg_color=active_palette["surface"])
themed(options, fg_color="surface")
options.pack(fill="x")
audio_quality = ctk.StringVar(value="192 kbps")
video_quality = ctk.StringVar(value="1080p")
playlist_var = ctk.BooleanVar(value=False)
keep_raw_var = ctk.BooleanVar(value=False)
quality_row = ctk.CTkFrame(options, fg_color="transparent")
quality_row.pack(fill="x", padx=18, pady=(16, 9))
audio_label = ctk.CTkLabel(quality_row, text=tr("audio"), font=("Segoe UI", 12))
themed(audio_label, text_color="text")
audio_label.grid(row=0, column=0, sticky="w", padx=(0, 10))
audio_menu = ctk.CTkOptionMenu(quality_row, variable=audio_quality, values=["128 kbps", "192 kbps", "256 kbps", "320 kbps"], width=135, height=35,
                               fg_color=active_palette["soft"], button_color=active_palette["soft_hover"],
                               button_hover_color=active_palette["border"], text_color=active_palette["text"])
themed(audio_menu, fg_color="soft", button_color="soft_hover", button_hover_color="border", text_color="text")
audio_menu.grid(row=0, column=1, sticky="w", padx=(0, 28))
video_label = ctk.CTkLabel(quality_row, text=tr("video"), font=("Segoe UI", 12))
themed(video_label, text_color="text")
video_label.grid(row=0, column=2, sticky="w", padx=(0, 10))
video_menu = ctk.CTkOptionMenu(quality_row, variable=video_quality, values=["360p", "480p", "720p", "1080p", "1440p", "2160p"], width=115, height=35,
                              fg_color=active_palette["soft"], button_color=active_palette["soft_hover"],
                              button_hover_color=active_palette["border"], text_color=active_palette["text"])
themed(video_menu, fg_color="soft", button_color="soft_hover", button_hover_color="border", text_color="text")
video_menu.grid(row=0, column=3, sticky="w")
quality_row.grid_columnconfigure(4, weight=1)
playlist_check = ctk.CTkCheckBox(options, text=tr("playlist"), variable=playlist_var, font=("Segoe UI", 12),
                                 checkbox_width=18, checkbox_height=18, fg_color=active_palette["accent"], hover_color=active_palette["accent_hover"])
themed(playlist_check, text_color="text", fg_color="accent", hover_color="accent_hover")
playlist_check.pack(anchor="w", padx=18, pady=(6, 6))
raw_check = ctk.CTkCheckBox(options, text=tr("raw"), variable=keep_raw_var, font=("Segoe UI", 12),
                            checkbox_width=18, checkbox_height=18, fg_color=active_palette["accent"], hover_color=active_palette["accent_hover"])
themed(raw_check, text_color="muted", fg_color="accent", hover_color="accent_hover")
raw_check.pack(anchor="w", padx=18, pady=(0, 16))

action_row = ctk.CTkFrame(card_inner, fg_color="transparent")
action_row.pack(fill="x", pady=(22, 0))
download_icon = load_image("download.png", (20, 20))
start_button = ctk.CTkButton(action_row, text=f"{tr('start')}  ·  MP3", image=download_icon, compound="left",
                             height=56, corner_radius=12, font=("Segoe UI", 14, "bold"), command=start_selected_download,
                             fg_color=active_palette["accent"], hover_color=active_palette["accent_hover"])
themed(start_button, fg_color="accent", hover_color="accent_hover", text_color="#ffffff")
start_button.pack(fill="x")

secondary_row = ctk.CTkFrame(card_inner, fg_color="transparent")
secondary_row.pack(fill="x", pady=(11, 0))
batch_icon = load_image("batch.png", (17, 17))
folder_icon = load_image("folder.png", (17, 17))
batch_button = ctk.CTkButton(secondary_row, text=tr("batch"), image=batch_icon, compound="left", width=170, height=38,
                             corner_radius=11, command=start_batch, fg_color=active_palette["soft"], hover_color=active_palette["soft_hover"])
themed(batch_button, fg_color="soft", hover_color="soft_hover", text_color="text")
batch_button.pack(side="left")
folder_button = ctk.CTkButton(secondary_row, text=tr("folder"), image=folder_icon, compound="left", width=125, height=38,
                              corner_radius=11, command=choose_or_open_folder, fg_color=active_palette["soft"], hover_color=active_palette["soft_hover"])
themed(folder_button, fg_color="soft", hover_color="soft_hover", text_color="text")
folder_button.pack(side="right")

status_row = ctk.CTkFrame(card_inner, fg_color="transparent")
status_row.pack(fill="x", pady=(21, 7))
status_label = ctk.CTkLabel(status_row, text=tr("progress"), font=("Segoe UI", 10, "bold"))
themed(status_label, text_color="muted")
status_label.pack(side="left")
progress = ctk.CTkProgressBar(card_inner, height=8, corner_radius=5, progress_color=active_palette["accent"], fg_color=active_palette["track"])
themed(progress, progress_color="accent", fg_color="track")
progress.set(0)
progress.pack(fill="x")

log_header = ctk.CTkFrame(card_inner, fg_color="transparent")
log_header.pack(fill="x", pady=(19, 6))
log_title = ctk.CTkLabel(log_header, text=tr("log"), font=("Segoe UI", 10, "bold"))
themed(log_title, text_color="accent_text")
log_title.pack(side="left")
clear_button = ctk.CTkButton(log_header, text=tr("clear"), width=68, height=27, font=("Segoe UI", 10),
                             fg_color="transparent", hover_color=active_palette["soft_hover"], command=lambda: (log_box.configure(state="normal"), log_box.delete("1.0", "end"), log_box.configure(state="disabled")))
themed(clear_button, text_color="muted", hover_color="soft_hover")
clear_button.pack(side="right")
log_box = ctk.CTkTextbox(card_inner, height=86, corner_radius=12, fg_color=active_palette["input"],
                         border_width=1, border_color=active_palette["border"], font=("Consolas", 10), text_color=active_palette["muted"])
themed(log_box, fg_color="input", border_color="border", text_color="muted")
log_box.pack(fill="both", expand=True)
log_box.configure(state="disabled")
apply_theme("Dark")
set_download_mode(download_mode.get())
root.mainloop()
