# Transcription Studio



**Record or upload audio and get a text transcript — powered by your own OpenAI API key.** 


## ⬇️ Download

### [Download Transcription Studio for Windows — v1.2.0](https://github.com/JurajMa/transcription/releases/download/v1.2.0/TranscriptionStudio_Setup_1.2.0.exe)

One-click installer · Windows 10+ · No Python required. · You only pay OpenAI per use, this app is free





![Transcription Studio UI](static/screenshot.png)

> **🔑 Bring Your Own Key (BYOK)** — You need your own OpenAI API key to use this app. Get one at [platform.openai.com/api-keys](https://platform.openai.com/api-keys). This means you:
> - Use OpenAI's recommended file-transcription model, `gpt-transcribe`, in this release
> - **Control your own usage and costs** directly through OpenAI. **This app is free**, you only pay OpenAI for transcription
> - Pay **far less** than with subscription-based transcription services
>
> ⚠️ **Always [set usage limits](https://platform.openai.com/settings/organization/limits) on your API key. The key passes through the app's local server to OpenAI and is not saved by the app. Paste at your own risk — never share this app with untrusted users.**

## Why use this?

Transcription Studio is a lightweight, self-hosted alternative to Wispr Flow. Paste your OpenAI API key, press record or drop in your audio file, and receive a transcript. The app does not save a permanent copy of your recording or API key. It uses temporary local audio files while processing and cleans them up afterwards.

| | Transcription Studio | Wispr Flow |
|---|---|---|
| **Cost** | This app is free, Pay-per-use for the model directly via your own OpenAI API key (🥜) | Monthly subscription |
| **Setup** | One-click install + API key | Download desktop app, create account |
| **Privacy** | Audio sent to OpenAI API; temporary local files cleaned up after processing | Audio processed by Wispr's servers |
| **Flexibility** | Source-available, customisable, CLI + web UI | Closed-source desktop app |

## Installation

The easiest way to get started is to download the Windows installer from the [Releases](../../releases) page on GitHub. Run the installer, launch the app, paste your OpenAI API key, and start transcribing — no Python or terminal required.

> ⚠️ **Windows SmartScreen warning:** The installer is not code-signed, so Windows may show a warning saying the app is from an "unknown publisher". This is normal for independent software.
>
> **To install:** Click **"More info"** → then click **"Run anyway"**

## How it works

1. Audio is split into overlapping chunks (~4.5 min each) to stay within API limits.
2. Each chunk is sent to the OpenAI transcription API (`gpt-transcribe` by default), without a task-instruction prompt or previous transcript text.
3. Overlapping text between chunks is automatically deduplicated.
4. The final stitched transcript is displayed and can be copied or downloaded.

## Features

- 🎙️ **Record directly** in the app or drag & drop / upload audio files
- 🎵 **Multi-format support** — WAV, M4A, MP3, MP4, AAC, FLAC, OGG, WEBM (auto-converted to WAV)
- 🔐 **Your API key** — enter per session, or optionally autofill from Windows Credential Manager
- 🗑️ **No persistent audio storage** — temporary processing files are cleaned up after transcription
- ⚡ **Intelligent chunking** with overlap and deduplication for seamless long-form transcripts
- 💾 **Copy or save** the transcript as a `.txt` file

## Changelog

### v1.2.1
- Added optional Windows credential autofill, automatic F4 tray startup, and sanitized transcription errors.

Optional autofill: open **Credential Manager → Windows Credentials → Add a generic credential**. Address: `TranscriptionStudio/OpenAI/APIKey`. Username: `TranscriptionStudio`. Password: your OpenAI API key. Restart the app. With a saved key and microphone access, Windows starts in the tray with F4 enabled.

### v1.2.0
- Switched file transcription to OpenAI's recommended `gpt-transcribe` model.
- Removed the task-instruction prompt and previous-chunk transcript context from API requests; chunk overlap and deduplication remain.
- Ensured the Windows build bundles FFmpeg for microphone recording conversion.

### v1.1.0
- Added Windows hotkey mode (`F4`) for start/stop recording while minimized to tray.
- Added tray workflow and on-screen status indicator (recording, success, error).
- Hotkey transcriptions now auto-copy to clipboard when processing completes.

## Privacy & security

- **API key** — kept in memory for the session and sent through the local server to OpenAI. The app does not save keys; Windows can supply a credential you stored manually.
- **Audio data** — the open app keeps the selected recording in memory so it can be transcribed again. The local server writes temporary files during processing and attempts to delete them when processing ends, including after an error. Audio chunks are sent to the OpenAI API. The app does not intentionally save a permanent audio copy.
- **Transcripts** — displayed in the app. Nothing is saved unless you explicitly save or copy the text.

## Disclaimer

THIS SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT.

**IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER LIABILITY**, WHETHER IN AN ACTION OF CONTRACT, TORT, OR OTHERWISE, ARISING FROM, OUT OF, OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE. THIS INCLUDES, WITHOUT LIMITATION, ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, INCLUDING BUT NOT LIMITED TO LOSS OF DATA, LOSS OF PROFITS, BUSINESS INTERRUPTION, OR ANY FINANCIAL LOSSES.

By using this software, you acknowledge and agree that:

- **You are solely responsible for your OpenAI API key.** The author is not responsible for any unauthorised access to, misuse of, or charges incurred on your API key, whether resulting from your own actions, third-party access, security breaches, or any other cause.
- **You are solely responsible for all costs** incurred through the OpenAI API. The author has no control over and accepts no liability for API pricing, usage charges, or billing disputes.
- **You are solely responsible for the security of your system and network.** The author makes no guarantees regarding the security of data in transit or at rest and is not liable for any data breaches, interceptions, or leaks.
- **You are solely responsible for compliance** with all applicable laws, regulations, and third-party terms of service (including OpenAI's usage policies) in your jurisdiction.
- **Audio data and transcripts** are processed at your own risk. The author is not responsible for the accuracy, completeness, or suitability of any transcription output.
- **The author does not provide any technical support, security guarantees, or uptime commitments** for this software.

Use of this software is entirely at your own risk.

## License

© Juraj Mavračić 2025. All rights reserved.

This software is proprietary. No part of this software may be reproduced, distributed, or transmitted in any form or by any means without the prior written permission of the author, except for personal, non-commercial use as made available through official releases.

---

# For Developers

The desktop app is Windows-only. Use Python 3.13 with Tkinter, the Microsoft Edge WebView2 Runtime, and `ffmpeg.exe` in the project root. Run these commands from the project root in PowerShell.

## Running from source

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe desktop.py
```

For the browser UI, run `.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000` and open [localhost:8000](http://localhost:8000). Browser mode has no native tray, global F4 hotkey, or credential autofill.

The WAV CLI is `transcribe_audio.py`; use `--help` for options. It reads `OPENAI_API_KEY` from the process environment.

## Project structure

```text
desktop.py              Windows window, tray, F4 hotkey and recording indicator
windows_credentials.py  Read-only Windows credential lookup
app.py                  Local FastAPI server
transcription/          Audio chunking and transcription service
transcribe_audio.py     WAV command-line interface
static/                 UI, styles and local audio monitoring
tests/                  Python and JavaScript checks
scripts/build.py        Windows build helper
build_windows.spec      PyInstaller configuration
installer.iss           Windows installer configuration
```

## Desktop packaging

After the source setup above, install Inno Setup 6 and put its compiler (`ISCC.exe`) on `PATH`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe scripts/build.py
ISCC.exe installer.iss
```

Outputs: `dist/TranscriptionStudio/TranscriptionStudio.exe` (requires the entire surrounding folder) and `installer_output/TranscriptionStudio_Setup_<version>.exe`. Set the release version in `app.py` and `installer.iss` before building.

## Tests

Run `.\.venv\Scripts\python.exe -m unittest discover -s tests`. Run each `tests/test_*.cjs` script with Node.js for the UI checks.
