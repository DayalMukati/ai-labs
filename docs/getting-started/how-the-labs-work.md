# How the labs work

Read this once before Lab 1. It takes 3 minutes.

## The app is done. The skills are yours.

```
multimodal-assistant/
├── app/          the chat app (server + page). You never edit this.
├── common/       helpers the skills call: ask(), askJson(), transcribe(), embeddings, PDF tools
├── skills/       ← YOU WRITE HERE. Empty at the start.
├── solutions/    the finished file for every lab, in case you get stuck
├── data/         sample images, the PDF handbook, the meeting recording
└── tools/        setup-check, try, catchup
```

The app looks in `skills/` for the files each skill needs. When all of a skill's files are there and load without errors, its chip in the header turns green and its buttons unlock.

| Chip | Meaning |
| --- | --- |
| `👁 See 🔒` (grey) | Locked: a file is missing. Hover to see which one. |
| `👁 See ✓` (green) | Ready: you can use it in the app. |
| `👁 See ⚠` (red) | Your file exists but has an error. Hover, or look at the `npm start` terminal, for the message. |

## The loop in every lab

1. **Create the file** in `skills/` with the exact name the guide gives (right-click `skills` → **New File**).
2. **Type each step's code** in order. Each step adds to the end of the file. Read the "what it does" note under it.
3. **Save** (Ctrl+S / Cmd+S). The app restarts by itself in about a second.
4. **Refresh the browser.** The skill turns green when its last file is in place.
5. **Try it in the app.** Every guide has a "See it in the app" section with exact clicks and the result to expect.
6. **Click "View code"** under any answer. The app shows the function from *your* file that produced it.

> [!TIP]
> Type the code rather than pasting it when you can. Typing is slower, but you will notice each line, and that is the point of the lab. Paste when you are short of time.

## The terminal view: `npm run try`

Every skill can also be run from a second terminal, without the app. This prints exactly what your function returns, plus a table of the calls it made (time and tokens):

```bash
npm run try -- see data/whiteboard.png "What is written inside the red circle?"
```

Use it when something in the app looks wrong and you want to see the raw result.

## Stuck? Catch up in one command

If you fall behind, copy the finished files for every lab up to the one you need:

```bash
npm run catchup -- 2      # copies the solutions for Labs 1 and 2 into skills/
```

If you had already written one of those files and it differs from the solution, your version is kept next to it as `skills/<name>.mine.ts.txt`, so nothing you typed is lost.

## Saved answers make re-runs free

The helpers save every model reply in `data/_cache`. Sending the exact same request again (same prompt, same image) returns the saved answer instantly, at no cost; you will see `saved answer` in the terminal. Change anything in the prompt and a fresh call is made. To always call the model, set `LLM_CACHE=0` in `.env`.

## About the screenshots

The pictures in these guides show what each screen looks like. Your answers will be worded differently, and may differ in detail, because models vary between runs and providers. Check the *shape* of the result (the fields, the checks, the citations), and compare numbers with the source file.

## Keep the goal in view

Every lab ends with the same question: *what can the assistant do now that it couldn't before?* By the capstone, one chat box will see, read, listen, find and protect, and you will have written every line that does it.
