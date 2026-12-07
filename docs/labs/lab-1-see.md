# Lab 1: See

**Module 1 · Introduction to multimodal AI** · about 20 minutes · 1 file

**What the assistant can do after this lab:** chat about any image you show it (a whiteboard photo, an invoice, a chart), remember the conversation, and say "I can't read that" instead of guessing.

| Concept from the module | Where you meet it in this lab |
| --- | --- |
| Modalities and representations | An image goes to the model as tokens next to your text. You will watch the token count change with image size. |
| Vision-language models | One call carries the image *and* the question. |
| Use cases | Whiteboards, invoices and charts, all with the same 10 lines of code. |
| Limits | Small text at low resolution, numbers read off a line chart, and the instruction to say "not readable". |

## Before you start

- The app is running (`npm start`) and open in your browser. Every skill shows 🔒.
- Behind? Nothing to catch up on: this is the first lab.

---

## File 1 of 1: `skills/see.ts`

Create a new file called `see.ts` inside the `skills` folder.

### Step 1: Import the helper

```ts title="skills/see.ts"
/**
 * Lab 1 · see.ts: chat about images
 * The app calls see() for every chat message until Lab 4 adds the library.
 */
import { ask, USAGE, type Media } from "../common/llm.js";
```

**What it does:** `ask()` sends text plus any images to whichever model you set in `.env` (Claude, Gemini or OpenAI) and returns the reply as text. `USAGE` is a list where `ask()` records the time and tokens of every call. `Media` is a file path or an image already in memory.

> [!NOTE]
> The import ends in `.js` even though the file is `llm.ts`. That's how TypeScript ES modules name their imports; it is not a typo.

### Step 2: Write the standing instructions

```ts title="skills/see.ts"
// Standing instructions for every answer: read carefully, never guess.
export const SYSTEM =
  "You are a helpful assistant that reads images carefully. Copy numbers and names exactly as printed. " +
  "If something is not visible or not readable, say so instead of guessing. " +
  "When asked for JSON, reply with the JSON only.";
```

**What it does:** a *system prompt* is sent with every message. It doesn't answer anything itself; it sets the rules. Each sentence here targets a known weakness of vision models:

- *Copy exactly as printed*: models like to "tidy" numbers and names.
- *Say so instead of guessing*: models would rather give a plausible answer than admit a blurry word.
- *JSON only*: makes the reply easy for code to use (Lab 2 builds on this).

### Step 3: Write the `see()` function

```ts title="skills/see.ts"
export type Turn = { role: "user" | "assistant"; text: string };

/** Answer a question about zero or more images, remembering the conversation so far. */
export async function see(question: string, images: Media[] = [], history: Turn[] = []) {
  // 1. Earlier turns go in as a short transcript, so follow-up questions make sense.
  const past = history.map((t) => `${t.role === "user" ? "User" : "Assistant"}: ${t.text}`).join("\n");
  const prompt = (past ? `Conversation so far:\n${past}\n\nUser: ` : "") + question;

  // 2. One call: the images plus the text. ask() returns the model's reply as text.
  const text = await ask(prompt, { images, system: SYSTEM, verbose: false });

  // 3. ask() logs time and tokens for every call; hand the last one to the app.
  return { text, usage: USAGE.at(-1) };
}
```

**What it does:**

1. The model has no memory between calls. To make "and what about the second item?" work, the app sends the earlier turns (`history`) and we paste them in front of the new question.
2. One `ask()` call carries the question, the images and the system prompt. Inside the model, the image is cut into patches and turned into tokens, so it sits in the same sequence as your words.
3. The app shows the time and token count under each answer. That comes from this `usage` value.

<details>
<summary><b>Check your file</b>: the complete <code>skills/see.ts</code></summary>

```ts full="skills/see.ts"
/**
 * Lab 1 · see.ts: chat about images
 * The app calls see() for every chat message until Lab 4 adds the library.
 */
import { ask, USAGE, type Media } from "../common/llm.js";

// Standing instructions for every answer: read carefully, never guess.
export const SYSTEM =
  "You are a helpful assistant that reads images carefully. Copy numbers and names exactly as printed. " +
  "If something is not visible or not readable, say so instead of guessing. " +
  "When asked for JSON, reply with the JSON only.";

export type Turn = { role: "user" | "assistant"; text: string };

/** Answer a question about zero or more images, remembering the conversation so far. */
export async function see(question: string, images: Media[] = [], history: Turn[] = []) {
  // 1. Earlier turns go in as a short transcript, so follow-up questions make sense.
  const past = history.map((t) => `${t.role === "user" ? "User" : "Assistant"}: ${t.text}`).join("\n");
  const prompt = (past ? `Conversation so far:\n${past}\n\nUser: ` : "") + question;

  // 2. One call: the images plus the text. ask() returns the model's reply as text.
  const text = await ask(prompt, { images, system: SYSTEM, verbose: false });

  // 3. ask() logs time and tokens for every call; hand the last one to the app.
  return { text, usage: USAGE.at(-1) };
}
```

</details>

**Save the file.** In the `npm start` terminal you should see the app restart and the line `✓ See  Lab 1`. Refresh the browser: the **👁 See** chip is green.

> [!IMPORTANT]
> **Checkpoint:** the See chip is green. If it shows ⚠, hover over it for the error message; the most common cause is a missing bracket at the end of the function.

---

## See it in the app

### Try 1: read a whiteboard

1. Click the **whiteboard.png** tile in the gallery. It appears above the message box, with suggested questions.
2. Click the suggestion **What is written inside the red circle?** and press Enter.
3. **Expect:** the date written in the red circle, in a second or two. Below the answer: the time, the tokens in and out, and **View code**.
4. Click **View code**. The app shows the `see()` function from *your* file: the exact code that produced this answer.

![A whiteboard question with View code open](../images/lab1-chat.png)

### Try 2: ask a follow-up

Without attaching anything, type: `Who has to do something before Friday?`

**Expect:** a name and a task from the same whiteboard. Two things make this work: the app sends the last image again with your follow-up, and `history` (Step 3) gives the model the earlier turns, so "before Friday" is understood in context. Click **New chat** to start a conversation with no image.

### Try 3: turn the picture into data

Attach **whiteboard.png** again and click the suggestion **Turn this whiteboard into JSON: action items (owner, task, due), decisions and circled dates.**

**Expect:** JSON only, no sentences around it, because of the last line of `SYSTEM`. This is the start of Lab 2: when code needs to use the answer, ask for structure.

### Try 4: watch the tokens (representations)

The **Images sent at** setting under the message box shrinks the image before it is sent.

1. Attach **invoice_01.png** and ask `What is the GSTIN of the vendor?` with **original size**. Note the *tokens in*.
2. Ask the same question with **400**. Note the tokens again, and the answer.

**Expect:** far fewer tokens at 400 px, and a GSTIN that is wrong, partly unreadable or reported as not readable. Fewer pixels means fewer image tokens, which is cheaper and faster but loses small text.

| Width | Tokens in | Correct GSTIN? |
| --- | --- | --- |
| original | | |
| 800 | | |
| 400 | | |

### Try 5: find a limit

Attach **chart_revenue.png** and click **Read the AI-led share (%) for Q4 FY26 off the orange line.**

**Expect:** a number, but check it against the chart. Values printed on the image are read reliably; values *estimated from a line's position* are not. Models also miscount small objects: try **How many bars are in this chart? Number only.**

---

## Check from the terminal

In a second terminal:

```bash
npm run try -- see data/whiteboard.png "What is written inside the red circle?"
```

You get the same answer, then a table with the model, seconds and tokens for the call.

## Experiments (if you finish early)

1. **Remove the "say so" sentence** from `SYSTEM`, save, and ask about a word that isn't on the whiteboard: `What does the sticky note in the corner say?` Does it make something up? Put the sentence back.
2. **Change the role:** start `SYSTEM` with `You are an auditor.` and ask about **invoice_02.png**. Does the tone change?
3. **Two images at once:** attach **invoice_01.png** and **invoice_02.png** (📎 or drag both) and ask `Which invoice has the larger total?`

## If you're stuck

```bash
npm run catchup -- 1
```

## What the assistant can do now

It can see. Any image, any question, with memory of the conversation. But its answers are prose, and nothing checks them. In **Lab 2** it learns to *read* documents into checked data.
