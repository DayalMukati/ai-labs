# Multimodal AI: build an assistant that sees, reads, listens, finds and protects

In this workshop you build one thing: a **multimodal chat assistant**. You can show it a photo, an invoice, a chart, a PDF or a recording, or just speak to it, and it answers from all of them, with sources, and without being fooled by what's written inside a file.

The chat app is ready for you. What it can *do* is up to you. Every lab, you write one or two small files in the `skills/` folder, save them, and a new ability switches on in the app.

![The header of the app: six skills, locked until you build them](images/skill-tracker.png)

## How the labs build the assistant

| Lab | Skill it switches on | Files you write | Module in the training |
| --- | --- | --- | --- |
| [Lab 1](labs/lab-1-see.md) | **See**: chat about any image | `see.ts` | 1 · Introduction to multimodal AI |
| [Lab 2](labs/lab-2-read.md) | **Read**: invoices and charts into checked data | `invoice-schema.ts`, `invoice-checks.ts`, `read.ts` | 2 · Vision-language models |
| [Lab 3](labs/lab-3-listen.md) | **Listen**: recordings and voice questions | `listen.ts`, `minutes.ts` | 3 · Audio and speech |
| [Lab 4](labs/lab-4-find.md) | **Find**: search a PDF, pictures and audio, answer with citations | `chunks.ts`, `library.ts` | 4 · Multimodal embeddings and retrieval |
| [Lab 5](labs/lab-5-protect.md) | **Protect**: hidden instructions, personal data, evaluation | `guard.ts`, `evaluate.ts` | 5 · Generation, safety and evaluation |
| [Capstone](labs/capstone.md) | **Combine**: one assistant that uses everything | `assistant.ts` | 6 · Capstone |

Each lab page walks you through its files **one step at a time**: type a short piece of code, read what it does, then see the result in the app. At the end of every file there is a "check your file" box with the complete file.

## What you need

- A GitHub account (for Codespaces), **or** a laptop with Node.js 20 or newer.
- An API key for one AI provider: Anthropic (Claude), Google (Gemini) or OpenAI. Your trainer may give you one.
- Basic JavaScript or TypeScript. You will not need any machine-learning background.

Start with [Setup](getting-started/setup.md), then read [How the labs work](getting-started/how-the-labs-work.md). Both take about 10 minutes.

> [!NOTE]
> All sample files (invoices, claim notes, the ID card, the policy handbook and the meeting) are fictitious and made for this workshop.
