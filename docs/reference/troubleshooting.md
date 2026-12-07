# Troubleshooting

Find your symptom, apply the fix, and try again. Run every `npm run ...` command from the main `multimodal-assistant` folder.

> [!TIP]
> Two places show errors: the **`npm start` terminal**, and the **skill chip** in the app (hover a red ⚠ chip for its message).

## The app

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| The chip stays 🔒 after you saved | File name or folder is wrong | Hover the chip: it names the file it wants. The file must be in `skills/` and named exactly, e.g. `invoice-checks.ts`, not `invoice_checks.ts` |
| The chip is red ⚠ | Your file has an error | Hover the chip or read the terminal. Usually a missing `}` or `)`, a typo in an import, or a step pasted in the wrong order. Compare with "Check your file" in the guide |
| The chip turned green but the page doesn't show it | The page was loaded before the restart | Refresh the browser |
| Nothing happens when you save | `npm start` was stopped | Run `npm start` again in the first terminal |
| `EADDRINUSE` on `npm start` | The app is already running in another terminal | Use that one, or stop it with Ctrl+C. Or run on another port: `PORT=3001 npm start` (PowerShell: `$env:PORT=3001; npm start`) |
| Codespaces: the page won't open | The port wasn't forwarded | Open the **PORTS** tab, find 3000, click the globe icon |
| The library is empty again | The app restarts when you save a skill, and the library lives in memory | Add the sources again from the Library panel |
| "View code" shows the wrong code | The function name changed | Keep the function names exactly as in the guide; the app looks them up by name |

## API keys and models

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `No API key` | `.env` missing or key empty | Copy `.env.example` to `.env` and add one key. Check it isn't saved as `.env.txt` |
| `401` or `authentication` error | Wrong or expired key | Check for typos or spaces; ask your trainer for a new key |
| `404` or `model not found` | The default model name has changed | Set the current name in `.env` (`ANTHROPIC_MODEL=`, `GEMINI_MODEL=` or `OPENAI_MODEL=`) and restart `npm start` |
| `429` or rate-limit errors | Too many calls at once on a shared key | Wait 30 seconds and try again |
| `ZodError` | The model's JSON didn't match the schema, even after one repair | Try again; if it keeps happening, check your schema against the guide |
| The answer never changes | You're getting a saved answer | Change the prompt, delete `data/_cache`, or set `LLM_CACHE=0` in `.env` |

## Installs and downloads

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `npm install` fails on `onnxruntime-node` | It tried to download a GPU add-on | Check `.npmrc` is in the folder, then run `npm install` again |
| `npm install` fails on `sharp` | A proxy blocked its download | Use Codespaces or a hotspot |
| Model download hangs (setup-check, Lab 3 or 4) | The network blocks `huggingface.co` | Use Codespaces or a hotspot and run `npm run setup-check` once |
| Node version warning | Node older than 20 | Install Node 22 LTS |

## Lab-specific

| Symptom | Lab | Fix |
| --- | --- | --- |
| `Not a file in data/` | Any | Use the sample tiles or 📎 attach: the app reads only files inside `data/` |
| Transcription is very slow | 3, 4 | Set `LOCAL_WHISPER_MODEL=Xenova/whisper-base.en` (or `whisper-tiny.en`) in `.env` and restart `npm start` |
| `Microphone not available` | 3 | Allow the microphone in the browser's address bar. In Codespaces, open the app in its own browser tab. Or attach a voice memo instead |
| No sound from 🔊 Read aloud | 3 | Check the volume; some browsers need one click on the page first |
| `Unsupported file type` | 4 | Add PDFs, PNG/JPG/WEBP images, or WAV/MP3/M4A/WEBM audio |
| Redaction misses a value | 5 | OCR read it differently from your pattern. Look at the `found` list and adjust the regular expression |
| `Protect is not ready` when clicking Evaluate | 5 | Evaluation needs both Read (Lab 2) and Protect (Lab 5) to be green |

> [!NOTE]
> Still stuck after two tries? Raise your hand, pair with a neighbour, or run `npm run catchup -- N` and keep going. Your own version is kept as `skills/<name>.mine.ts.txt`.
