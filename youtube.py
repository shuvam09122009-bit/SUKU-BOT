from pathlib import Path
import yt_dlp

DOWNLOADS = Path("downloads")
DOWNLOADS.mkdir(exist_ok=True)

def search_and_download(query):
    options = {
        "format": "bestaudio/best",
        "outtmpl": str(DOWNLOADS / "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "default_search": "ytsearch1",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(query, download=True)
        if info and "entries" in info:
            info = next((item for item in info["entries"] if item), None)
        if not info:
            raise RuntimeError("No matching audio found.")
        path = DOWNLOADS / f"{info['id']}.mp3"
        if not path.exists():
            candidates = list(DOWNLOADS.glob(f"{info['id']}.*"))
            if not candidates:
                raise RuntimeError("Downloaded audio file was not found.")
            path = candidates[0]
        return {"title": info.get("title", "Unknown track"), "path": str(path)}
