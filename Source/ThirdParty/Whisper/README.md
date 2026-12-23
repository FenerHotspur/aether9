# whisper.cpp 1.9.5 (MIT)

Offline speech recognition. The game loads `whisper.dll` when the player turns the microphone on.

- Program: https://github.com/ggml-org/whisper.cpp, Windows x64 build of the same day as v1.9.5 (b5454), or v1.9.2; the script writes the chosen file to `Saved/A9_Whisper.json`
- Model: https://huggingface.co/ggerganov/whisper.cpp, `ggml-small-q5_1.bin`, MIT, 190 MB, SHA-256 `ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb`
- The files live in `ThirdParty/Whisper/` on the computer. They are not in Git because GitHub does not take files above 100 MB. `Tools/a9_whisper_indir.py` downloads and checks them.
- Without the files the game still works: questions can be chosen from the list.
