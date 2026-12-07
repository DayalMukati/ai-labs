# Setup

**Time:** about 10 minutes, plus a few minutes of downloads the first time.

By the end of this page the app is running and its header shows six skills, all locked. Pick **one** way to run it.

| | Codespaces (recommended) | Your own laptop |
| --- | --- | --- |
| Install anything? | No. It runs in your browser | Node.js 20+ and a code editor |
| Works on a locked-down office laptop? | Usually yes | Sometimes blocked |
| Microphone for Lab 3 | Yes, through the browser | Yes |

---

## Option A: GitHub Codespaces

### Step 1: Open a codespace

**Do:** open the workshop repository on GitHub, click the green **Code** button, choose the **Codespaces** tab, then **Create codespace on main**.

**You should see:** an editor (VS Code in your browser) open. In the terminal at the bottom, `npm install` runs by itself. Wait until it finishes and the prompt comes back (1–3 minutes).

### Step 2: Add your API key

When the codespace was created, a file called `.env` was made from `.env.example`. Open `.env` in the file list on the left and fill in **one** provider:

```
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...your key...
```

For Gemini use `LLM_PROVIDER=gemini` and `GEMINI_API_KEY=...`. For OpenAI use `LLM_PROVIDER=openai` and `OPENAI_API_KEY=...`.

> [!TIP]
> You can store the key as a Codespaces secret instead (GitHub → Settings → Codespaces → Secrets, name `ANTHROPIC_API_KEY`). Then you don't need to put it in `.env` at all.

Go on to [Step 3: Check everything](#step-3-check-everything).

---

## Option B: your own laptop

### Step 1: Check Node.js

**Do:** open a terminal (PowerShell on Windows) and run:

```bash
node --version
```

**You should see:** `v20` or higher. If not, install the LTS version from [nodejs.org](https://nodejs.org) and reopen the terminal. Use [VS Code](https://code.visualstudio.com) as your editor.

### Step 2: Get the files and install

Clone the repository (or unzip the copy your trainer shared), then:

```bash
cd multimodal-assistant
npm install
```

Then copy the settings file and fill in one provider, exactly as in Option A, Step 2:

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

> [!WARNING]
> Office networks sometimes block `huggingface.co` (where the local models download from) or the AI provider's website. If Step 3 fails on a download, use Codespaces or a phone hotspot.

---

## Step 3: Check everything

**Do:**

```bash
npm run setup-check
```

**You should see** a ✅ on every line:

```
Setup check · provider anthropic · model claude-sonnet-5-5

✅ API key found (ANTHROPIC_API_KEY)
   multimodal ready
✅ text call works
   The chart shows quarterly revenue rising ...
✅ image call works
✅ sample files present
✅ meeting recording: data/meeting.wav

Downloading local models for Labs 3 and 4 (about 1 GB the first time)…
✅ embedding models (CLIP, MiniLM) cached
✅ local Whisper cached

All set. Start the app with: npm start
```

The model downloads take a few minutes the first time only.

> [!IMPORTANT]
> **Checkpoint:** every line shows ✅. If one isn't, see [Troubleshooting](../reference/troubleshooting.md) or ask your trainer before the session starts.

## Step 4: Start the app

**Do:**

```bash
npm start
```

**You should see** in the terminal:

```
Multimodal assistant: open http://localhost:3000
  · See      Lab 1     create skills/see.ts in Lab 1
  · Read     Lab 2     create skills/invoice-schema.ts in Lab 2
  · Listen   Lab 3     create skills/listen.ts in Lab 3
  ...
```

Now open the app:

- **Codespaces:** a pop-up offers **Open in Browser**. If you missed it, open the **PORTS** tab next to the terminal and click the globe icon on port 3000.
- **Laptop:** open [http://localhost:3000](http://localhost:3000).

**You should see** the chat app with a gallery of sample files and six grey skills in the header, each with a 🔒.

![The app before Lab 1: every skill is locked](../images/app-locked.png)

Leave `npm start` running for the whole workshop. Open a **second terminal** (the **+** in the terminal panel) for any other command.

You're ready. Next: [How the labs work](how-the-labs-work.md).
