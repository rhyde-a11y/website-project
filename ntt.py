import random
import subprocess
import yt_dlp

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLDIoUOhQQPlXr63I_vwF9GD8sAKh77dWU"


def get_playlist_videos(url):
    """Fetches all video metadata from the given playlist URL."""
    ydl_opts = {
        "extract_flat": True,  # Fetch metadata fast without loading full video details
        "skip_download": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return info.get("entries", [])


def play_random_30s_clip(playlist_url):
    print("Fetching playlist information...")
    videos = get_playlist_videos(playlist_url)

    if not videos:
        print("No videos found in the playlist!")
        return

    # 1. Pick a random video from the list
    selected_video = random.choice(videos)
    video_url = f"https://www.youtube.com/watch?v={selected_video['id']}"
    print(f"\nSelected Video: {selected_video.get('title', 'Unknown')}")

    # 2. Get exact duration and streaming URL of the selected video
    ydl_opts = {"format": "bestaudio/best"}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(video_url, download=False)
        duration = info.get("duration", 0)
        stream_url = info.get("url")

    if duration < 35:
        start_time = 0
    else:
        # Pick a random start time that still leaves 30 seconds of video
        start_time = random.randint(0, int(duration) - 30)

    print(
        f"Playing 30-second clip starting at {start_time // 60}:{start_time % 60:02d}..."
    )

    # 3. Use FFmpeg to stream and play only that 30-second window
    ffmpeg_cmd = [
        "ffplay",
        "-ss",
        str(start_time),  # Seek start
        "-t",
        "30",  # Duration limit (30 seconds)
        "-nodisp",  # Play audio only (remove this flag if you want video display)
        "-autoexit",  # Close window automatically after 30s
        stream_url,
    ]

    subprocess.run(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    play_random_30s_clip(PLAYLIST_URL)