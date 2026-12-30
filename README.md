# GistorBit AI
 
**Long videos, short answers.** Upload a meeting recording or paste a YouTube link and get the transcript, summary, tasks and decisions, then ask questions about it.
 
![GistorBit](static/Gistorbit.png)
 
## Features
 
- Speech to text with Whisper (English) or Sarvam AI (Hinglish, translated to English)
- Meeting title and summary
- Action items, key decisions and open questions
- Chat with the video using RAG (retrieval augmented generation)
- Download the results as TXT or PDF
 
## How it works
 
```
file or YouTube link
  -> audio (yt-dlp, FFmpeg)
  -> transcript (Whisper or Sarvam)
  -> title, summary, tasks (LangChain + Groq)
  -> embeddings (HuggingFace + ChromaDB)
  -> chat and export
```
 
## Built with
 
Python, FastAPI, LangChain, Groq, Whisper, Sarvam AI, ChromaDB, HuggingFace, yt-dlp, FFmpeg, fpdf2 and HTML, CSS, JavaScript.
 
## Setup
 
You need Python, [FFmpeg](https://ffmpeg.org/) and, for YouTube links, [Deno](https://deno.com/).
 
```bash
git clone https://github.com/Sujaldidwaniya/GistorBit-AI.git
cd GistorBit-AI
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
 
On Python 3.13 or newer, also run `pip install audioop-lts`.
 
Create a `.env` file in the project folder:
 
```
GROQ_API_KEY=your_groq_key
SARVAM_API_KEY=your_sarvam_key
WHISPER_MODEL=small
```
 
The Sarvam key is needed only for Hinglish.
 
## Run
 
```bash
uvicorn api:app --reload      # web app at http://127.0.0.1:8000
python main.py                # terminal version
streamlit run app.py          # Streamlit version
```
 
## Project structure
 
```
api.py                 web server
main.py                terminal version
app.py                 Streamlit screen
core/transcriber.py    speech to text
core/summarizer.py     title and summary
core/extractor.py      tasks, decisions, questions
core/vector_store.py   search database
core/rag_engine.py     chat
core/exporter.py       TXT and PDF
utils/audio_processor.py   download, convert, split audio
static/                web page
```
 
## Current limitations
 
- Built for one user on a local machine: there is no login.
- Results are lost when the server restarts.
- Hindi text in PDFs needs a Windows font.
- Transcript text is sent to Groq, and Hinglish audio is sent to Sarvam.
 
## Author
 
[Sujaldidwaniya](https://github.com/Sujaldidwaniya)
 
