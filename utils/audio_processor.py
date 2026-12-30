import os
import yt_dlp
from pydub import AudioSegment

DOWNLOAD_DIR = "Downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def download_youtube_audio(url: str) -> str:
    opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "wav"}],
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        name = ydl.prepare_filename(info)
    return os.path.splitext(name)[0] + ".wav"


def convert_to_wav(path: str) -> str:
    out = os.path.splitext(path)[0] + "_converted.wav"
    AudioSegment.from_file(path).set_channels(1).set_frame_rate(16000).export(out, format="wav")
    return out


def chunk_audio(wav_path: str, chunk_minutes: int = 10) -> list:
    audio = AudioSegment.from_wav(wav_path)
    size = chunk_minutes * 60 * 1000
    chunks = []
    for i, start in enumerate(range(0, len(audio), size)):
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        audio[start:start + size].export(chunk_path, format="wav")
        chunks.append(chunk_path)
    return chunks


def process_input(source: str) -> list:
    if source.startswith(("http://", "https://")):
        source = download_youtube_audio(source)
    return chunk_audio(convert_to_wav(source))