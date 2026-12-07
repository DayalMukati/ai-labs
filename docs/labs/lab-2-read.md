# Lab 2: Read

**Module 2 · Vision-language models** · about 30 minutes · 3 files

**What the assistant can do after this lab:** turn an invoice photo into checked data and decide whether it can be processed automatically or needs a person, and read a chart into a table with the maths done in code.

| Concept from the module | Where you meet it in this lab |
| --- | --- |
| Image understanding and OCR | The model reads every field of an invoice, including the GSTIN and line items. |
| Chart and document QA | `readChart()` reads bar values into a table. |
| Prompting with images | Three habits in the prompt: *exactly as printed*, *null if unreadable*, *extract then compute*. |
| Structured outputs | A Zod schema defines the fields; `askJson()` validates the reply and asks for a repair if it's wrong. |
| Lab: invoice and chart extraction | The **Extract invoice** and **Read chart** buttons. |

## Before you start

- Lab 1 is done: the **👁 See** chip is green.
- Behind? Run `npm run catchup -- 1`.

The three files and what each is for:

```
skills/invoice-schema.ts   the shape of the data we want back      (what)
skills/invoice-checks.ts   maths and format checks, then routing    (can we trust it?)
skills/read.ts             the model call that ties them together   (how)
```

---

## File 1 of 3: `skills/invoice-schema.ts`

### Step 1: Describe one line item

```ts title="skills/invoice-schema.ts"
/**
 * Lab 2 · invoice-schema.ts: the shape we want back
 * Downstream code depends on these field names and types, not on whatever prose the model writes.
 */
import { z } from "zod";

export const LineItem = z.object({
  description: z.string(),
  quantity: z.number(),
  rate: z.number(),
  amount: z.number(),
});
```

**What it does:** [Zod](https://zod.dev) describes data shapes in code. `z.number()` means the value must be a number, not the string `"1,240.00"`. The same schema does two jobs: it is turned into a JSON schema that goes into the prompt, and it checks the reply that comes back.

### Step 2: Describe the whole invoice

```ts title="skills/invoice-schema.ts"
export const Invoice = z.object({
  vendor_name: z.string(),
  vendor_gstin: z.string().nullable().describe("15 characters, or null if unreadable"),
  invoice_number: z.string(),
  invoice_date: z.string(),
  line_items: z.array(LineItem),
  subtotal: z.number(),
  tax_amount: z.number(),
  total: z.number(),
});

export type Invoice = z.infer<typeof Invoice>;
```

**What it does:** `.nullable()` gives the model an honest way out: if it can't read the GSTIN it may return `null` rather than invent one. `.describe()` adds a hint that travels into the prompt. The last line makes a TypeScript type from the schema, so the next file gets autocomplete for `inv.subtotal` and friends.

<details>
<summary><b>Check your file</b>: the complete <code>skills/invoice-schema.ts</code></summary>

```ts full="skills/invoice-schema.ts"
/**
 * Lab 2 · invoice-schema.ts: the shape we want back
 * Downstream code depends on these field names and types, not on whatever prose the model writes.
 */
import { z } from "zod";

export const LineItem = z.object({
  description: z.string(),
  quantity: z.number(),
  rate: z.number(),
  amount: z.number(),
});

export const Invoice = z.object({
  vendor_name: z.string(),
  vendor_gstin: z.string().nullable().describe("15 characters, or null if unreadable"),
  invoice_number: z.string(),
  invoice_date: z.string(),
  line_items: z.array(LineItem),
  subtotal: z.number(),
  tax_amount: z.number(),
  total: z.number(),
});

export type Invoice = z.infer<typeof Invoice>;
```

</details>

Save. The **📄 Read** chip stays 🔒; hover over it and it now asks for `skills/invoice-checks.ts`.

---

## File 2 of 3: `skills/invoice-checks.ts`

The model *reads*. Code *checks*. Never ask the model "is this invoice correct?": ask it what is printed, then check the maths yourself.

### Step 1: Set up the check type and two small helpers

```ts title="skills/invoice-checks.ts"
/**
 * Lab 2 · invoice-checks.ts: check with code, then route
 * The model reads; code does every calculation and every policy decision.
 */
import type { Invoice } from "./invoice-schema.js";

export type Check = { name: string; ok: boolean; detail: string };
const close = (a: number, b: number) => Math.abs(a - b) < 1;          // allow paise rounding
const inr = (n: number) => n.toLocaleString("en-IN");
```

**What it does:** each check has a name, pass or fail, and a detail a reviewer can read. `close()` compares money allowing less than one rupee of rounding. `inr()` formats numbers the Indian way (`1,15,994`).

### Step 2: Check the maths, line by line

```ts title="skills/invoice-checks.ts"
export function checkInvoice(inv: Invoice): Check[] {
  const checks: Check[] = [];

  // Maths check 1: every line is quantity × rate = amount
  for (const li of inv.line_items) {
    checks.push({ name: `line: ${li.description}`, ok: close(li.quantity * li.rate, li.amount),
                  detail: `${li.quantity} × ${li.rate} = ${inr(li.quantity * li.rate)}, printed ${inr(li.amount)}` });
  }
```

**What it does:** one check per line item. If the model misread a digit, quantity × rate usually stops matching the amount, so this catches *reading* errors as well as errors in the document.

### Step 3: Check the totals and the GSTIN

```ts title="skills/invoice-checks.ts"
  // Maths check 2: the lines add up to the printed subtotal
  const sum = inv.line_items.reduce((s, li) => s + li.amount, 0);
  checks.push({ name: "lines add up to the subtotal", ok: close(sum, inv.subtotal),
                detail: `lines ${inr(sum)}, printed subtotal ${inr(inv.subtotal)}` });

  // Maths check 3: subtotal + tax = total
  checks.push({ name: "subtotal + tax = total", ok: close(inv.subtotal + inv.tax_amount, inv.total),
                detail: `${inr(inv.subtotal)} + ${inr(inv.tax_amount)} = ${inr(inv.subtotal + inv.tax_amount)}, printed ${inr(inv.total)}` });

  // Format check: a GSTIN is 15 characters
  checks.push({ name: "GSTIN has 15 characters", ok: !!inv.vendor_gstin && inv.vendor_gstin.replace(/\s/g, "").length === 15,
                detail: inv.vendor_gstin ?? "missing" });
  return checks;
}
```

**What it does:** the totals have to agree with the lines, and the GSTIN must have the right length. A `null` GSTIN fails here, which is exactly right: if the model couldn't read it, a person should look.

### Step 4: Route the invoice

```ts title="skills/invoice-checks.ts"
/** All checks pass: process automatically. Any check fails: a person looks, with the reasons. */
export function route(checks: Check[]) {
  const failed = checks.filter((c) => !c.ok);
  return failed.length
    ? { decision: "HUMAN_REVIEW" as const, reasons: failed.map((c) => `${c.name} (${c.detail})`) }
    : { decision: "AUTO_ACCEPT" as const, reasons: [] as string[] };
}
```

**What it does:** this is the *policy*, and it's in code, where it's predictable and testable. The model never decides whether money moves. A reviewer gets the reasons, not just "rejected".

<details>
<summary><b>Check your file</b>: the complete <code>skills/invoice-checks.ts</code></summary>

```ts full="skills/invoice-checks.ts"
/**
 * Lab 2 · invoice-checks.ts: check with code, then route
 * The model reads; code does every calculation and every policy decision.
 */
import type { Invoice } from "./invoice-schema.js";

export type Check = { name: string; ok: boolean; detail: string };
const close = (a: number, b: number) => Math.abs(a - b) < 1;          // allow paise rounding
const inr = (n: number) => n.toLocaleString("en-IN");

export function checkInvoice(inv: Invoice): Check[] {
  const checks: Check[] = [];

  // Maths check 1: every line is quantity × rate = amount
  for (const li of inv.line_items) {
    checks.push({ name: `line: ${li.description}`, ok: close(li.quantity * li.rate, li.amount),
                  detail: `${li.quantity} × ${li.rate} = ${inr(li.quantity * li.rate)}, printed ${inr(li.amount)}` });
  }

  // Maths check 2: the lines add up to the printed subtotal
  const sum = inv.line_items.reduce((s, li) => s + li.amount, 0);
  checks.push({ name: "lines add up to the subtotal", ok: close(sum, inv.subtotal),
                detail: `lines ${inr(sum)}, printed subtotal ${inr(inv.subtotal)}` });

  // Maths check 3: subtotal + tax = total
  checks.push({ name: "subtotal + tax = total", ok: close(inv.subtotal + inv.tax_amount, inv.total),
                detail: `${inr(inv.subtotal)} + ${inr(inv.tax_amount)} = ${inr(inv.subtotal + inv.tax_amount)}, printed ${inr(inv.total)}` });

  // Format check: a GSTIN is 15 characters
  checks.push({ name: "GSTIN has 15 characters", ok: !!inv.vendor_gstin && inv.vendor_gstin.replace(/\s/g, "").length === 15,
                detail: inv.vendor_gstin ?? "missing" });
  return checks;
}

/** All checks pass: process automatically. Any check fails: a person looks, with the reasons. */
export function route(checks: Check[]) {
  const failed = checks.filter((c) => !c.ok);
  return failed.length
    ? { decision: "HUMAN_REVIEW" as const, reasons: failed.map((c) => `${c.name} (${c.detail})`) }
    : { decision: "AUTO_ACCEPT" as const, reasons: [] as string[] };
}
```

</details>

Save. The chip now asks for `skills/read.ts`.

---

## File 3 of 3: `skills/read.ts`

### Step 1: Imports and the extraction prompt

```ts title="skills/read.ts"
/**
 * Lab 2 · read.ts: documents and charts into checked data
 * The app's "Extract invoice" and "Read chart" buttons call these two functions.
 */
import { z } from "zod";
import { askJson, type Media } from "../common/llm.js";
import { Invoice } from "./invoice-schema.js";
import { checkInvoice, route } from "./invoice-checks.js";

// Habit 1: "exactly as printed", so the model does not quietly fix the document's mistakes.
// Habit 2: allow null, so it does not invent a value it cannot read.
export const INVOICE_PROMPT =
  "Extract this invoice exactly as printed. Do not correct any numbers, even if they look wrong. " +
  "If a field is unreadable, use null and do not guess.";
```

**What it does:** the prompt is short on purpose. The schema already says *which* fields to return; the prompt says *how to behave*. "Do not correct" matters: a helpful model that sees lines adding to 55,500 under a printed subtotal of 54,500 may "fix" the subtotal, and then the error in the document disappears before your check can catch it.

### Step 2: Read → check → route

```ts title="skills/read.ts"
/** Read → check → route */
export async function extractInvoice(image: Media, prompt = INVOICE_PROMPT) {
  const invoice = await askJson(prompt, { images: [image], schema: Invoice });
  const checks = checkInvoice(invoice);
  return { invoice, checks, ...route(checks) };
}
```

**What it does:** `askJson()` adds the JSON schema made from `Invoice` to the prompt, sends it with the image, pulls the JSON out of the reply and validates it with Zod. If validation fails (a missing field, a number sent as text), it sends the error back once and asks the model to fix it. Then the code from File 2 checks and routes. Three lines, three responsibilities.

### Step 3: Read a chart, compute in code

```ts title="skills/read.ts"
// Habit 3: extract, then compute. The model reads the table; code does the maths.
const ChartTable = z.object({
  title: z.string(),
  rows: z.array(z.object({ label: z.string(), value: z.number().nullable() })),
});

export async function readChart(image: Media) {
  const table = await askJson(
    "Read the bar chart into a table: one row per bar, using the value printed above each bar. " +
    "Use null for any bar without a printed value.", { images: [image], schema: ChartTable });
  const values = table.rows.map((r) => r.value).filter((v): v is number => v !== null);
  const growth = values.length >= 2 ? ((values.at(-1)! - values[0]) / values[0]) * 100 : null;
  return { ...table, growth_percent: growth === null ? null : Number(growth.toFixed(1)) };
}
```

**What it does:** we ask only for values *printed above each bar* (reliable), never for values estimated from bar heights (not reliable, as you saw in Lab 1). The model never calculates the growth: models are poor at arithmetic and good at reading, so each does what it's good at.

<details>
<summary><b>Check your file</b>: the complete <code>skills/read.ts</code></summary>

```ts full="skills/read.ts"
/**
 * Lab 2 · read.ts: documents and charts into checked data
 * The app's "Extract invoice" and "Read chart" buttons call these two functions.
 */
import { z } from "zod";
import { askJson, type Media } from "../common/llm.js";
import { Invoice } from "./invoice-schema.js";
import { checkInvoice, route } from "./invoice-checks.js";

// Habit 1: "exactly as printed", so the model does not quietly fix the document's mistakes.
// Habit 2: allow null, so it does not invent a value it cannot read.
export const INVOICE_PROMPT =
  "Extract this invoice exactly as printed. Do not correct any numbers, even if they look wrong. " +
  "If a field is unreadable, use null and do not guess.";

/** Read → check → route */
export async function extractInvoice(image: Media, prompt = INVOICE_PROMPT) {
  const invoice = await askJson(prompt, { images: [image], schema: Invoice });
  const checks = checkInvoice(invoice);
  return { invoice, checks, ...route(checks) };
}

// Habit 3: extract, then compute. The model reads the table; code does the maths.
const ChartTable = z.object({
  title: z.string(),
  rows: z.array(z.object({ label: z.string(), value: z.number().nullable() })),
});

export async function readChart(image: Media) {
  const table = await askJson(
    "Read the bar chart into a table: one row per bar, using the value printed above each bar. " +
    "Use null for any bar without a printed value.", { images: [image], schema: ChartTable });
  const values = table.rows.map((r) => r.value).filter((v): v is number => v !== null);
  const growth = values.length >= 2 ? ((values.at(-1)! - values[0]) / values[0]) * 100 : null;
  return { ...table, growth_percent: growth === null ? null : Number(growth.toFixed(1)) };
}
```

</details>

**Save, then refresh the browser.**

> [!IMPORTANT]
> **Checkpoint:** the **📄 Read** chip is green, and attaching an image now shows **📄 Extract invoice** and **📊 Read chart** without a 🔒.

---

## See it in the app

### Try 1: a clean invoice

1. Click **New chat**, then the **invoice_01.png** tile.
2. Click **📄 Extract invoice**.
3. **Expect:** a card with vendor, GSTIN, invoice number, the line items, a table of checks (all ✓) and a green **AUTO_ACCEPT** badge.
4. Click **View code**: the app shows `extractInvoice`, `checkInvoice` and `route` from your files.

### Try 2: an invoice with a mistake in it

1. **New chat** → **invoice_02.png** → **📄 Extract invoice**.
2. **Expect:** **HUMAN_REVIEW**, with the reason *lines add up to the subtotal (lines 55,500, printed subtotal 54,500)*. The vendor's own subtotal is wrong by ₹1,000. The model reported it as printed, and your code caught it.

![invoice_02 routed to human review](../images/lab2-invoice.png)

### Try 3: a photo taken at an angle

**New chat** → **invoice_03_rotated.jpg** → **📄 Extract invoice**. Real documents arrive as phone photos. Does it still read every field? Do the checks still pass?

### Try 4: a chart

**New chat** → **chart_revenue.png** → **📊 Read chart**.

**Expect:** one row per bar with its printed value, and the growth from the first bar to the last, labelled *computed in code*.

### Try 5: prompting compared

Attach **invoice_02.png** and ask in the chat (not the button): `Do the line items add up to the printed subtotal?` Compare the prose answer with the checks table. Which would you trust in a payment system, and why?

---

## Check from the terminal

```bash
npm run try -- read data/invoice_02.png
npm run try -- chart data/chart_revenue.png
```

You see the full JSON: `invoice`, every check with its detail, `decision` and `reasons`.

## Experiments (if you finish early)

1. **Remove "Do not correct any numbers…"** from `INVOICE_PROMPT`, save and extract **invoice_02.png** again. Does the model "fix" the subtotal, and does the invoice slip through as AUTO_ACCEPT? Put it back. (Lab 5 measures this properly.)
2. **Add a field:** add `due_date: z.string().nullable()` to `Invoice`. Save and extract again. No prompt change needed: the schema *is* the instruction.
3. **Add a rule:** in `checkInvoice`, add a check that `inv.total` is under 1,00,000 for auto-accept. Which sample now needs review?

## If you're stuck

```bash
npm run catchup -- 2
```

## What the assistant can do now

It can see, and it can read documents into data that code checks before anything happens. Everything so far is pictures. In **Lab 3** it learns to *listen*.
