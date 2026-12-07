# Helper functions

The skills you write call a small set of helpers in `common/`. You never need to edit them, but it helps to know what each one does.

## `common/llm.ts`: talking to the model

| Function | What it does | Used in |
| --- | --- | --- |
| `ask(prompt, { images?, system?, maxTokens?, cache?, verbose? })` | Sends text plus any images or PDFs to the provider in `.env` and returns the reply as text. Records time and tokens in `USAGE`. | Labs 1, 3, 4 |
| `askJson(prompt, { schema, images?, system?, retries? })` | Like `ask()`, but adds the Zod schema to the prompt, parses the JSON from the reply and validates it. On a validation error it sends the error back once for a repair. Returns typed data. | Labs 2, 3, 5 |
| `transcribe(file, backend?)` | Speech to text. `"local"` runs Whisper on your machine (converting to 16 kHz WAV first); `"openai"` and `"gemini"` use the cloud. Returns `{ text, segments, backend, seconds }`. | Lab 3 |
| `USAGE` | A list with one entry per call: model, seconds, input and output tokens, number of images, whether it was a saved answer. | Lab 1 |
| `usageSummary()` | Prints `USAGE` as a table. `npm run try` calls it at the end. | tools |
| `Media` | The type for an image: a file path or a `Buffer`. | all |

## `common/embed.ts`: embeddings on your machine

Both models download once (about 400 MB together) and then run locally, with no API calls and no cost.

| Function | Model | What it does |
| --- | --- | --- |
| `embedTexts(texts)` | MiniLM (`Xenova/all-MiniLM-L6-v2`) | One vector per text, for matching questions to chunks |
| `clipEmbedImages(files)` | CLIP (`Xenova/clip-vit-base-patch32`) | One vector per picture |
| `clipEmbedTexts(texts)` | CLIP | One vector per short phrase, in the same space as the pictures |
| `topK(query, vectors, k)` | – | The `k` closest vectors by cosine similarity: `[{ index, score }]` |

## `common/pdf.ts`: PDF pages, text and figures

| Function | What it does |
| --- | --- |
| `pdfBlocks(file)` | Every text block and image on every page, with its page number and position (`bbox`) |
| `renderPage(file, page, outDir)` | Saves a page as a PNG and returns its path |
| `cropFigure(pagePng, bbox, out)` | Cuts one figure out of a rendered page |

## Settings in `.env`

| Setting | Default | What it changes |
| --- | --- | --- |
| `LLM_PROVIDER` | `anthropic` | `anthropic`, `gemini` or `openai` |
| `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY` | – | The key for your provider |
| `ANTHROPIC_MODEL`, `GEMINI_MODEL`, `OPENAI_MODEL` | see `.env.example` | The model used by `ask()` and `askJson()` |
| `LOCAL_WHISPER_MODEL` | `Xenova/whisper-small` | Smaller is faster and less accurate: `whisper-base`, `whisper-tiny` |
| `OPENAI_TRANSCRIBE_MODEL` | see `.env.example` | Cloud speech-to-text model |
| `LLM_CACHE` | on | `0` makes every request a fresh call |
| `PORT` | `3000` | The app's port |

Restart `npm start` after changing `.env`.

## Commands

| Command | What it does |
| --- | --- |
| `npm run setup-check` | Checks the key, a text call, an image call, the sample files and downloads the local models |
| `npm start` | Runs the app on port 3000 and restarts it whenever a file in `skills/` changes |
| `npm run try -- <skill> [file or question]` | Runs one skill in the terminal and prints its raw result. Skills: `see`, `read`, `chart`, `listen`, `minutes`, `find`, `pictures`, `triage`, `redact`, `eval`, `ask` |
| `npm run catchup -- N` | Copies the solutions for Labs 1 to N into `skills/`, keeping your own versions as `.mine.ts.txt` |
| `npm run make-audio` | Makes your own `data/meeting.wav` from `data/meeting_script.txt` with your computer's voice (optional) |
