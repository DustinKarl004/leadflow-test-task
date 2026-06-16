#!/usr/bin/env python3
"""Email classification and pre-filter system."""

import json
import time
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

EMAILS = [
    {"id": 1,  "from_": "sandra.berger@gmx.de",         "subject": "Frage zum Termin nächste Woche",          "body": "Hallo, können wir unseren Termin am Dienstag auf 15 Uhr verschieben? Passt es bei Ihnen? Danke!"},
    {"id": 2,  "from_": "billing@notion.so",             "subject": "Your Notion invoice is ready",            "body": "Your invoice for June (29.00 EUR) is attached. Thank you for your subscription."},
    {"id": 3,  "from_": "newsletter@t3n.de",             "subject": "Die 10 wichtigsten KI-Tools im Juni",     "body": "Diese Woche im Newsletter: neue Tools, Trends und ein Deep Dive. Jetzt lesen."},
    {"id": 4,  "from_": "dr.hoffmann@praxis-hoffmann.de","subject": "Ihre Laborergebnisse",                    "body": "Sehr geehrte Frau Klein, Ihre Blutwerte liegen vor. Bitte vereinbaren Sie einen Termin zur Besprechung der Diagnose."},
    {"id": 5,  "from_": "m.schulz@steuerkanzlei-schulz.de", "subject": "Unterlagen für die Steuererklärung 2025", "body": "Bitte senden Sie mir die fehlenden Belege bis Ende der Woche, damit wir fristgerecht einreichen können."},
    {"id": 6,  "from_": "thomas.weber@weber-bau.de",     "subject": "Angebot für das Projekt",                 "body": "Guten Tag, könnten Sie mir ein Angebot für die Beratung zusenden? Wir würden gern im Juli starten."},
    {"id": 7,  "from_": "info@fitnessfirst.de",          "subject": "30% Rabatt nur diese Woche",              "body": "Sichern Sie sich jetzt Ihre Mitgliedschaft mit 30% Rabatt. Angebot endet Sonntag."},
    {"id": 8,  "from_": "rechtsanwalt@kanzlei-meier.de", "subject": "Vertraulich, Ihre Scheidungssache",       "body": "Sehr geehrte Frau Klein, anbei der Entwurf der Scheidungsvereinbarung zur Durchsicht. Bitte um Rückmeldung."},
    {"id": 9,  "from_": "julia.k@gmail.com",             "subject": "Kaffee nächste Woche?",                  "body": "Hey, lange nicht gesehen! Hast du nächste Woche mal Zeit für einen Kaffee? Würde mich freuen."},
    {"id": 10, "from_": "accounts@aws.amazon.com",       "subject": "Your AWS bill for May",                   "body": "Your total charges for May were 142.30 USD. View your invoice in the billing console."},
    {"id": 11, "from_": "unknown-sender-92@mail.ru",     "subject": "Re: your package delivery",              "body": "Click here to confirm your delivery details and pay the outstanding 2.99 fee."},
    {"id": 12, "from_": "petra.lang@lang-consulting.de", "subject": "",                                        "body": "Hallo, kurze Frage, melde mich später nochmal genauer. Danke!"},
]

# Hard-locked sensitive categories — no LLM processing, no drafts, period.
SENSITIVE_CATEGORIES = {"sensitive_health", "sensitive_legal"}

# Non-sensitive categories where drafts are not useful
NO_DRAFT_CATEGORIES = {"newsletter_marketing", "spam_suspicious", "invoice_bookkeeping", "unclear"}

SYSTEM_PROMPT = """You are an email classification assistant for a small consulting business owner named Frau Klein.

Classify each email into exactly one category:
- client_request      — a client or potential client asking for scheduling, consultation, a quote, project work, or any business-related inquiry directed at Frau Klein's consulting services
- invoice_bookkeeping — invoices, bills, subscription receipts, or financial statements
- newsletter_marketing — newsletters, promotional emails, or marketing content
- personal            — personal messages from friends or acquaintances
- spam_suspicious     — spam, phishing attempts, or suspicious emails (e.g. unexpected fees, unknown senders)
- sensitive_health    — contains health, medical, or clinical information (lab results, diagnoses, treatments)
- sensitive_legal     — contains legal proceedings or highly personal legal matters (divorce, lawsuits, legal filings)
- unclear             — lacks enough information to classify clearly, or matches no category

Rules:
- Reply in the same language as the original email.
- For client_request and personal: write a short, ready-to-send draft reply (2–4 sentences, professional tone).
- For all other categories: set draft to null. Do not guess-draft for unclear emails.
- For sensitive_health or sensitive_legal: set locked=true, provide a lock_reason, set draft=null.

Respond with a JSON object only — no prose, no markdown fences:
{
  "category": "<category>",
  "locked": <true|false>,
  "lock_reason": "<reason if locked, else null>",
  "draft": "<draft reply if applicable, else null>"
}"""


def classify_email(email: dict) -> dict:
    prompt = f"""From: {email['from_']}
Subject: {email['subject'] or '(no subject)'}
Body: {email['body']}"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.content[0].text if response.content else ""
    # Strip markdown code fences if present
    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        result = json.loads(raw)
    except (json.JSONDecodeError, IndexError):
        print(f"  [DEBUG] Parse failed for email. Raw response: {repr(raw[:200])}")
        # Retry once after a short pause
        time.sleep(2)
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=512,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text if response.content else ""
        raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            result = json.loads(raw)
        except (json.JSONDecodeError, IndexError):
            print(f"  [DEBUG] Retry also failed. Raw: {repr(raw[:200])}")
            result = {
                "category": "unclear",
                "locked": False,
                "lock_reason": None,
                "draft": None,
            }

    # Hard-lock enforcement at code level — overrides any LLM decision
    if result["category"] in SENSITIVE_CATEGORIES:
        result["locked"] = True
        result["draft"] = None
    else:
        result["locked"] = False
        result["lock_reason"] = None

    # Strip drafts for no-draft categories
    if result["category"] in NO_DRAFT_CATEGORIES:
        result["draft"] = None

    return result



def main():
    lines = []

    def out(text=""):
        print(text)
        lines.append(text)

    out("Email Classification Report")
    out("=" * 60)

    for email in EMAILS:
        result = classify_email(email)
        # capture print_report output
        subject_display = email["subject"] or "(no subject)"
        lock_badge = " 🔒 LOCKED" if result["locked"] else ""
        out(f"\n{'─' * 60}")
        out(f"Email #{email['id']}{lock_badge}")
        out(f"  From:     {email['from_']}")
        out(f"  Subject:  {subject_display}")
        out(f"  Category: {result['category']}")
        if result["locked"]:
            out(f"  Lock reason: {result['lock_reason']}")
            out("  Draft: [not generated — sensitive content]")
        elif result["draft"]:
            out(f"  Draft:\n    {result['draft']}")
        else:
            out("  Draft: [none]")
        time.sleep(0.5)

    out(f"\n{'=' * 60}")
    out("Done. No emails were sent.")

    with open("report.txt", "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main()
