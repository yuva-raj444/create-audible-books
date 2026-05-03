# Create Audible Books

A desktop GUI tool that turns pasted English or any language text into an MP3 using Microsoft Edge TTS voices.

## Features
- CustomTkinter-based UI for easy text input.
- Tamil and English voice selection from Edge TTS.
- Adjustable speech speed (0.5x–2.0x).
- Progress feedback while generating audio.

## Requirements
- Python 3.9+
- `customtkinter`
- `edge-tts`

Install dependencies:

```bash
pip install customtkinter edge-tts
```

## Usage
Run the app:

```bash
python book.py
```

Steps:
1. Paste text into the input box.
2. Select a voice from the dropdown.
3. Adjust the speech speed if needed.
4. Click **Save as MP3**.

The generated file is saved as `generated_audio.mp3` in the current directory.

## Notes
- Voice list is loaded on startup from the Edge TTS API.
- Large text is normalized to remove extra whitespace before synthesis.
- can reach rate limit if try to process large amount of words in a single go
- try process chapter bt chapter or page by page
