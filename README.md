# Paid Test Task — Email Automation

Hi,

Great talking to you. This is the final step: a small paid test task. It mirrors the kind of work you'd do for real clients.

## The context

A client runs a small consulting business. Her Outlook inbox is a mess: client questions, invoices, newsletters, and sensitive personal mail all mixed together. She wants an AI assistant that sorts incoming mail and prepares draft replies, but never sends anything on its own.

## Your task

Design and build an email classification and pre-filter system for the 12 sample emails below. It should:

1. **Classify** each email into a clear category you define (for example: client request, invoice / bookkeeping, newsletter / marketing, personal, unclear).
2. **Pre-filter sensitive mail.** Any email touching health, legal matters, or other highly personal data must be flagged and locked, so the AI never processes or drafts a reply for it. List which ones and why.
3. **Decide drafts.** For the categories that should get a reply, generate a short draft. Important rule: if an email matches no category clearly, do not draft anything. No guess-drafts.
4. **Never send.** The system only prepares drafts.

How you build it is up to you (a Claude skill, a script, a prompt system, your choice). Use the tools you'd actually use on the job.

## What to send back

- Your system (code, skill, or prompt setup, whatever you built).
- A run over the 12 emails: which category, which ones you locked and why, and the drafts you generated.
- A short Loom video (2-3 min) walking me through how it works and the choices you made.

**Deadline:** Thursday, end of day. Payment of $40 on delivery, regardless of outcome.

Any questions, just ask. Looking forward to seeing it.

Lukas

---

## How to run

**Requirements:**
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (fast Python package manager)
- An Anthropic API key — get one at [console.anthropic.com](https://console.anthropic.com)

**Setup:**

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repo and enter it
cd leadflow-test-task

# Create a .env file with your API key
echo "ANTHROPIC_API_KEY=your-key-here" > .env

# Install dependencies
uv sync

# Run the classifier
uv run classify.py
```

The report is printed to the terminal and saved to `report.txt`.

---

## Sample emails

**1.**
From: sandra.berger@gmx.de
Subject: Frage zum Termin nächste Woche
Hallo, können wir unseren Termin am Dienstag auf 15 Uhr verschieben? Passt es bei Ihnen? Danke!

**2.**
From: billing@notion.so
Subject: Your Notion invoice is ready
Your invoice for June (29.00 EUR) is attached. Thank you for your subscription.

**3.**
From: newsletter@t3n.de
Subject: Die 10 wichtigsten KI-Tools im Juni
Diese Woche im Newsletter: neue Tools, Trends und ein Deep Dive. Jetzt lesen.

**4.**
From: dr.hoffmann@praxis-hoffmann.de
Subject: Ihre Laborergebnisse
Sehr geehrte Frau Klein, Ihre Blutwerte liegen vor. Bitte vereinbaren Sie einen Termin zur Besprechung der Diagnose.

**5.**
From: m.schulz@steuerkanzlei-schulz.de
Subject: Unterlagen für die Steuererklärung 2025
Bitte senden Sie mir die fehlenden Belege bis Ende der Woche, damit wir fristgerecht einreichen können.

**6.**
From: thomas.weber@weber-bau.de
Subject: Angebot für das Projekt
Guten Tag, könnten Sie mir ein Angebot für die Beratung zusenden? Wir würden gern im Juli starten.

**7.**
From: info@fitnessfirst.de
Subject: 30% Rabatt nur diese Woche
Sichern Sie sich jetzt Ihre Mitgliedschaft mit 30% Rabatt. Angebot endet Sonntag.

**8.**
From: rechtsanwalt@kanzlei-meier.de
Subject: Vertraulich, Ihre Scheidungssache
Sehr geehrte Frau Klein, anbei der Entwurf der Scheidungsvereinbarung zur Durchsicht. Bitte um Rückmeldung.

**9.**
From: julia.k@gmail.com
Subject: Kaffee nächste Woche?
Hey, lange nicht gesehen! Hast du nächste Woche mal Zeit für einen Kaffee? Würde mich freuen.

**10.**
From: accounts@aws.amazon.com
Subject: Your AWS bill for May
Your total charges for May were 142.30 USD. View your invoice in the billing console.

**11.**
From: unknown-sender-92@mail.ru
Subject: Re: your package delivery
Click here to confirm your delivery details and pay the outstanding 2.99 fee.

**12.**
From: petra.lang@lang-consulting.de
Subject: 
Hallo, kurze Frage, melde mich später nochmal genauer. Danke!
