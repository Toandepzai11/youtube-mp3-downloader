import sys

import imageio_ffmpeg
from yt_dlp import YoutubeDL


def download_playlist_mp3_isolated(
    playlist_url: str,
    output_dir: str = "./downloads",
) -> None:
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": {"default": f"{out_dir}/%(title).100s.%(ext)s"},
        "noplaylist": True,
        "writethumbnail": True,
        "keepvideo": False,
        "ffmpeg_location": ffmpeg_exe,
        "js_runtimes": {"node": {}},
        "remote_components": ["ejs:github"],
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
        ydl.download([playlist_url])


if __name__ == "__main__":
    url = (
        sys.argv[1]
        if len(sys.argv) > 1
        else input("Enter public YouTube playlist URL: ").strip()
    )
    if not url:
        print("No URL provided. Exiting.")
        sys.exit(1)

    download_playlist_mp3_isolated(url)
    print("\nDone! Check the 'mp3' subfolder inside your 'downloads' folder.")
