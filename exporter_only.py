import sys
import imageio_ffmpeg
from yt_dlp import YoutubeDL

def main():
    if len(sys.argv) < 3:
        print("Usage: exporter_only.py <url> <out_dir>", file=sys.stderr)
        sys.exit(2)

    url = sys.argv[1].strip()
    out_dir = sys.argv[2].strip()
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    ydl_opts = {
        "cookiefile": "cookies.txt",
        "format": "bestaudio/best",
        "outtmpl": {"default": f"{out_dir}/%(title).100s.%(ext)s"},
        "noplaylist": True,
        "writethumbnail": True,
        "keepvideo": False,
        "ffmpeg_location": ffmpeg_exe,
        "js_runtimes": {"node": {}},
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "320",
            },
            {
                "key": "FFmpegThumbnailsConvertor",
                "format": "jpg",
                "when": "before_dl",
            },
            {
                "key": "FFmpegMetadata",
                "add_metadata": True,
                "add_chapters": True,
                "add_infojson": False,
            },
            {
                "key": "EmbedThumbnail",
                "already_have_thumbnail": False,
            },
        ],
        "ignoreerrors": False,
        "quiet": False,
    }

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

if __name__ == "__main__":
    main()