# Lab 3: Listen

**Module 3 · Audio and speech** · about 25 minutes · 2 files

**What the assistant can do after this lab:** transcribe a meeting with timestamps, guess who said what, write minutes with owners and due dates, and take a question by voice and answer out loud, showing how long each step took.

| Concept from the module | Where you meet it in this lab |
| --- | --- |
| Speech to text (Whisper) | `transcribeAudio()` runs Whisper on your own machine, or a cloud model if you switch the backend. |
| Text to speech | **🔊 Read aloud** under every answer, using the browser's built-in voice. |
| Diarisation (who spoke) | `labelSpeakers()`: a first guess from the words alone, and why real systems listen to the voices instead. |
| Realtime voice agents and latency | The **🎤** button: speech → text → answer → speech, with the time of each stage. |
| Lab: transcribe and summarise | **🎧 Transcribe**, then **Make minutes**. |

## Before you start

- Labs 1 and 2 are done: **See** and **Read** are green.
- Behind? Run `npm run catchup -- 2`.
- `data/meeting.wav` is a 70-second, two-person meeting about a claims OCR pilot. Its script is in `data/meeting_script.txt` if you want to compare the transcript with what was said.

> [!NOTE]
> The first transcription downloads the Whisper model (about 250 MB) if `setup-check` hasn't already, then takes 20–60 seconds on a laptop CPU. Later runs are faster.

---

## File 1 of 2: `skills/listen.ts`

### Step 1: Imports and a time formatter

```ts title="skills/listen.ts"
/**
 * Lab 3 · listen.ts: speech to text, with timestamps and speakers
 * The app calls transcribeAudio() for an attached recording and for every 🎤 voice question.
 */
import { ask, transcribe } from "../common/llm.js";

const mmss = (s: number) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
```

**What it does:** `transcribe()` is the helper that runs speech-to-text. `mmss()` turns 93.4 seconds into `01:33`.

### Step 2: Transcribe, keeping the timestamps

```ts title="skills/listen.ts"
/** Whisper on this machine by default; set backend to "openai" or "gemini" to use a cloud model. */
export async function transcribeAudio(file: string, backend: "local" | "openai" | "gemini" = "local") {
  const t = await transcribe(file, backend);
  // Each segment keeps its start time, so answers can later cite "meeting.wav @01:30".
  const lines = t.segments.length
    ? t.segments.map((s) => `[${mmss(s.start)}] ${s.text}`)
    : [t.text];
  return { text: t.text, lines, seconds: t.seconds, backend: t.backend };
}
```

**What it does:**

- With `"local"`, the helper converts the file to 16 kHz mono (what Whisper expects) and runs Whisper on your CPU. The audio never leaves the machine, which matters for recordings containing customer data.
- Whisper returns *segments*, each with a start and end time. We keep the start time on every line. In Lab 4 these timestamps become citations: "meeting.wav @01:30".
- Cloud backends may return plain text without segments; then we keep the text as one line.

### Step 3: Guess who said what

```ts title="skills/listen.ts"
/**
 * Who said what? A real system uses a diarisation model on the audio itself.
 * As a first pass we ask the language model to guess from the words alone.
 */
export async function labelSpeakers(lines: string[]) {
  return ask("This is a meeting transcript with timestamps. Prefix each line with the most likely speaker " +
             "(use names if they are said, otherwise Speaker A, Speaker B). Keep the timestamps and the words " +
             "exactly; change nothing else.\n\n" + lines.join("\n"), { verbose: false });
}
```

**What it does:** Whisper writes *what* was said, not *who* said it. Diarisation models (pyannote, or cloud speech APIs) find speakers by the sound of each voice. Here we take a cheaper shortcut: the language model guesses from the conversation (questions and answers usually alternate). You will see where that works and where it doesn't.

<details>
<summary><b>Check your file</b>: the complete <code>skills/listen.ts</code></summary>

```ts full="skills/listen.ts"
/**
 * Lab 3 · listen.ts: speech to text, with timestamps and speakers
 * The app calls transcribeAudio() for an attached recording and for every 🎤 voice question.
 */
import { ask, transcribe } from "../common/llm.js";

const mmss = (s: number) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

/** Whisper on this machine by default; set backend to "openai" or "gemini" to use a cloud model. */
export async function transcribeAudio(file: string, backend: "local" | "openai" | "gemini" = "local") {
  const t = await transcribe(file, backend);
  // Each segment keeps its start time, so answers can later cite "meeting.wav @01:30".
  const lines = t.segments.length
    ? t.segments.map((s) => `[${mmss(s.start)}] ${s.text}`)
    : [t.text];
  return { text: t.text, lines, seconds: t.seconds, backend: t.backend };
}

/**
 * Who said what? A real system uses a diarisation model on the audio itself.
 * As a first pass we ask the language model to guess from the words alone.
 */
export async function labelSpeakers(lines: string[]) {
  return ask("This is a meeting transcript with timestamps. Prefix each line with the most likely speaker " +
             "(use names if they are said, otherwise Speaker A, Speaker B). Keep the timestamps and the words " +
             "exactly; change nothing else.\n\n" + lines.join("\n"), { verbose: false });
}
```

</details>

Save. The **🎧 Listen** chip now asks for `skills/minutes.ts`.

---

## File 2 of 2: `skills/minutes.ts`

### Step 1: The shape of good minutes

```ts title="skills/minutes.ts"
/**
 * Lab 3 · minutes.ts: a transcript becomes minutes you can act on
 */
import { z } from "zod";
import { askJson } from "../common/llm.js";

export const Minutes = z.object({
  meeting_title: z.string(),
  decisions: z.array(z.string()),
  action_items: z.array(z.object({ owner: z.string().nullable(), task: z.string(), due: z.string().nullable() })),
  risks: z.array(z.string()),
  numbers_mentioned: z.array(z.string()).describe("every amount, percentage or count, exactly as said"),
});
```

**What it does:** the same idea as the invoice schema in Lab 2, applied to audio. Once speech is text, everything from Lab 2 works on it. `owner` and `due` are nullable so the model doesn't invent an owner for a task nobody took. `numbers_mentioned` collects figures exactly as said, so you can check them against the recording.

### Step 2: Write the minutes

```ts title="skills/minutes.ts"
export async function makeMinutes(transcript: string) {
  return askJson("Write minutes for this meeting. Only use what was said; " +
                 "use null for an owner or due date nobody mentioned.\n\nTRANSCRIPT:\n" + transcript,
                 { schema: Minutes });
}
```

**What it does:** "Only use what was said" is the summarising version of "exactly as printed". Summaries are where models add plausible extras, such as a deadline or an owner that sounds right.

<details>
<summary><b>Check your file</b>: the complete <code>skills/minutes.ts</code></summary>

```ts full="skills/minutes.ts"
/**
 * Lab 3 · minutes.ts: a transcript becomes minutes you can act on
 */
import { z } from "zod";
import { askJson } from "../common/llm.js";

export const Minutes = z.object({
  meeting_title: z.string(),
  decisions: z.array(z.string()),
  action_items: z.array(z.object({ owner: z.string().nullable(), task: z.string(), due: z.string().nullable() })),
  risks: z.array(z.string()),
  numbers_mentioned: z.array(z.string()).describe("every amount, percentage or count, exactly as said"),
});

export async function makeMinutes(transcript: string) {
  return askJson("Write minutes for this meeting. Only use what was said; " +
                 "use null for an owner or due date nobody mentioned.\n\nTRANSCRIPT:\n" + transcript,
                 { schema: Minutes });
}
```

</details>

**Save, then refresh the browser.**

> [!IMPORTANT]
> **Checkpoint:** the **🎧 Listen** chip is green, and the **🎤** button next to the message box is active.

---

## See it in the app

### Try 1: transcribe the meeting

1. **New chat** → click the **meeting.wav** tile → **🎧 Transcribe**.
2. **Expect** (after 20–60 seconds the first time): the transcript, one line per segment, each starting with a timestamp like `[00:12]`. The header shows the backend (`local`) and how long it took.
3. Open `data/meeting_script.txt` and compare. Look at numbers ("ninety six percent"), names (Rahul) and the date.

### Try 2: who said what?

Click **Who said what?** under the transcript.

**Expect:** each line prefixed with Speaker A or Speaker B. Check it against the script. It's usually right when the speakers alternate question and answer, and wrong when one person speaks twice in a row, because it never heard the voices.

### Try 3: minutes

Click **Make minutes**.

**Expect:** a title, decisions (keep human review above five lakh), action items with owners and due dates (Rahul: table detection, Friday; the 50-document gold set, next Wednesday, with **no owner**, because nobody said a name for it), risks (Legal hasn't cleared external APIs) and the numbers mentioned.

![Minutes from the meeting](../images/lab3-minutes.png)

### Try 4: ask by voice (realtime and latency)

1. **New chat**, attach **invoice_01.png**.
2. Click **🎤**, allow the microphone, ask *"What is the total on this invoice?"* and click **🎤** again to stop.
3. **Expect:** your words appear as text, the answer appears, and the browser reads it aloud. Under the answer, a bar shows the three stages: **speech→text**, **AI** and **text→speech**, with seconds for each.

A natural spoken reply starts within about 0.8 seconds. Which stage is your biggest? Realtime voice systems close the gap by streaming every stage (speech-to-speech models skip the text step altogether).

> [!TIP]
> No microphone, or the browser blocks it? Record a voice memo on your phone, attach it with 📎 and use **🎧 Transcribe**.

### Try 5: listen to any answer

Click **🔊 Read aloud** under any earlier answer. This is text-to-speech by the browser, free and instant, but with a robotic voice. Neural TTS voices sound human and cost a call per answer.

---

## Check from the terminal

```bash
npm run try -- listen data/meeting.wav
npm run try -- minutes data/meeting.wav
```

## Experiments (if you finish early)

1. **Smaller and bigger Whisper:** in `.env`, set `LOCAL_WHISPER_MODEL=Xenova/whisper-tiny.en` and restart `npm start`. Transcribe again: compare speed and accuracy on the numbers. (Try `Xenova/whisper-base.en` too.)
2. **Cloud speech to text:** if you have an OpenAI or Gemini key, change the default backend in `transcribeAudio` to `"openai"` or `"gemini"`. What do you gain (speed, accuracy) and what do you give up (privacy, segments)?
3. **Your own meeting:** record a 30-second voice memo of yourself setting two tasks with deadlines, attach it, transcribe it and make minutes.

## If you're stuck

```bash
npm run catchup -- 3
```

## What the assistant can do now

It can see, read and listen. That's the end of Day 1. But each file is handled on its own, and it can only answer about what's attached right now. In **Lab 4** it gets a *library*: a PDF, pictures and the meeting, searchable together, with citations.
