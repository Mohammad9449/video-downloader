import os
import uuid
import yt_dlp
import imageio_ffmpeg

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# جلب مسار ffmpeg من المكتبة اللي نزلناها
FFMPEG_PATH = imageio_ffmpeg.get_ffmpeg_exe()

def download_media(url: str, mode: str = "video") -> str:
    file_id = str(uuid.uuid4())
    out_template = os.path.join(DOWNLOAD_DIR, file_id + ".%(ext)s")

    ydl_opts = {
        "outtmpl": out_template,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "ffmpeg_location": FFMPEG_PATH, # هنا بنقوله فين الـ ffmpeg
    }

    if mode == "audio":
        ydl_opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })
    else:
        ydl_opts.update({
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
            "merge_output_format": "mp4",
        })

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        
        if mode == "audio":
            base, _ = os.path.splitext(filename)
            filename = base + ".mp3"

    if not os.path.exists(filename):
        raise FileNotFoundError("الملف ما نزل، جرب رابط تاني")

    return os.path.basename(filename)