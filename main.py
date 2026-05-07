import json
import os
import re
import textwrap
import csv
import subprocess
from datetime import datetime
from urllib import error, request


def ask_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please enter a value.")


def ask_choice(prompt: str, choices: list[str]) -> str:
    normalized = {c.lower(): c for c in choices}
    options = ", ".join(choices)
    while True:
        value = input(f"{prompt} ({options}): ").strip().lower()
        if value in normalized:
            return normalized[value]
        print(f"Please choose one of: {options}")


def ask_optional(prompt: str) -> str:
    return input(prompt).strip()


def ask_yes_no(prompt: str) -> bool:
    while True:
        value = input(f"{prompt} (yes/no): ").strip().lower()
        if value in {"yes", "y"}:
            return True
        if value in {"no", "n"}:
            return False
        print("Please answer with yes or no.")


def ask_multichoice(prompt: str, choices: list[str]) -> list[str]:
    normalized = {c.lower(): c for c in choices}
    options = ", ".join(choices)
    while True:
        raw = input(f"{prompt} (comma-separated: {options}): ").strip().lower()
        selected = [item.strip() for item in raw.split(",") if item.strip()]
        if not selected:
            print("Please choose at least one option.")
            continue
        invalid = [item for item in selected if item not in normalized]
        if invalid:
            print(f"Invalid choice(s): {', '.join(invalid)}. Valid options: {options}")
            continue
        deduped: list[str] = []
        for item in selected:
            value = normalized[item]
            if value not in deduped:
                deduped.append(value)
        return deduped


def generate_subject(use_case: str, purpose: str, sender_name: str, sender_role: str, company: str) -> str:
    if use_case == "job":
        return f"Interest in opportunities - {sender_name}, {sender_role}"
    if use_case == "collaboration":
        return f"Collaboration proposal from {company}"
    if use_case == "sales":
        return f"{company}: Helping with {purpose}"
    return f"{purpose} - message from {sender_name}"


def formal_email(data: dict[str, str]) -> str:
    subject = generate_subject(
        data["use_case"],
        data["purpose"],
        data["sender_name"],
        data["sender_role"],
        data["sender_company"],
    )
    greeting_name = data["recipient_name"] if data["recipient_name"] else data["recipient_role"]
    intro_line = (
        f"My name is {data['sender_name']}, and I am a {data['sender_role']} at {data['sender_company']}."
    )
    value_line = (
        f"I am reaching out regarding {data['purpose']}. "
        f"{data['value_proposition']}"
    )
    cta_line = data["call_to_action"]
    closing_line = (
        "If this sounds relevant, I would be happy to share more details "
        "or schedule a quick call at your convenience."
    )

    body = f"""Subject: {subject}

Dear {greeting_name},

{intro_line}

{value_line}

{cta_line}

{closing_line}

Thank you for your time and consideration.

Best regards,
{data['sender_name']}
{data['sender_role']}
{data['sender_company']}
{data['sender_contact']}
"""
    return textwrap.dedent(body).strip()


def informal_email(data: dict[str, str]) -> str:
    subject = generate_subject(
        data["use_case"],
        data["purpose"],
        data["sender_name"],
        data["sender_role"],
        data["sender_company"],
    )
    greeting_name = data["recipient_name"] if data["recipient_name"] else "there"

    body = f"""Subject: {subject}

Hi {greeting_name},

I hope you are doing well. I am {data['sender_name']} from {data['sender_company']}.

I am reaching out about {data['purpose']}. {data['value_proposition']}

{data['call_to_action']}

Would love to connect if this is useful for you.

Thanks,
{data['sender_name']}
{data['sender_contact']}
"""
    return textwrap.dedent(body).strip()


def collect_email_data() -> dict[str, str]:
    print("\n=== Cold Mail Generator ===\n")
    email_type = ask_choice("Is this mail formal or informal?", ["formal", "informal"])
    use_case = ask_choice("Select the use-case", ["job", "sales", "collaboration", "general"])
    sender_name = ask_non_empty("Your full name: ")
    sender_role = ask_non_empty("Your role/designation: ")
    sender_company = ask_non_empty("Your company or organization: ")
    sender_contact = ask_non_empty("Your contact info (email/phone/LinkedIn): ")

    recipient_name = ask_optional("Recipient name (optional): ")
    recipient_role = ask_non_empty("Recipient role (e.g., Hiring Manager, Founder): ")
    recipient_company = ask_non_empty("Recipient company: ")

    purpose = ask_non_empty(
        "Main purpose of this cold mail (job opportunity, collaboration, sales, etc.): "
    )
    value_proposition = ask_non_empty(
        "Why should the recipient care? (your value proposition in 1-2 lines): "
    )
    call_to_action = ask_non_empty(
        "What action do you want from recipient? (reply, call, meeting, referral): "
    )

    tone = ask_choice("Preferred tone", ["professional", "friendly", "confident", "neutral"])
    additional_context = ask_optional("Any additional context to include (optional): ")

    data = {
        "email_type": email_type,
        "use_case": use_case,
        "sender_name": sender_name,
        "sender_role": sender_role,
        "sender_company": sender_company,
        "sender_contact": sender_contact,
        "recipient_name": recipient_name,
        "recipient_role": recipient_role,
        "recipient_company": recipient_company,
        "purpose": purpose,
        "value_proposition": value_proposition,
        "call_to_action": call_to_action,
        "tone": tone,
        "additional_context": additional_context,
    }
    return data


def apply_tone(email_text: str, tone: str) -> str:
    if tone == "professional":
        return email_text
    if tone == "friendly":
        return email_text.replace("Thank you for your time and consideration.", "Thanks a lot for your time.")
    if tone == "confident":
        return email_text.replace(
            "If this sounds relevant, I would be happy to share more details or schedule a quick call at your convenience.",
            "I am confident this can create strong value, and I would welcome a quick call to discuss next steps.",
        )
    if tone == "neutral":
        return email_text
    return email_text


def apply_use_case_details(email_text: str, data: dict[str, str]) -> str:
    role = data["recipient_role"]
    company = data["recipient_company"]
    if data["use_case"] == "job":
        line = f"I am especially interested in potential roles at {company} and would value your guidance as a {role}."
    elif data["use_case"] == "sales":
        line = f"I believe this can support your goals as {role} at {company}, especially in terms of measurable business impact."
    elif data["use_case"] == "collaboration":
        line = f"I see a strong collaboration fit with {company}, and I would love to explore what we can build together."
    else:
        return email_text

    return email_text.replace("\nThank you for your time and consideration.", f"\n{line}\n\nThank you for your time and consideration.")


def add_optional_context(email_text: str, context: str) -> str:
    if not context:
        return email_text
    insertion = f"\nAdditional context: {context}\n"
    return email_text.replace("\nThank you for your time and consideration.", insertion + "\nThank you for your time and consideration.")


def save_email_to_file(email_text: str, use_case: str, sender_name: str) -> str:
    os.makedirs("output", exist_ok=True)
    slug_name = re.sub(r"[^a-z0-9]+", "-", sender_name.lower()).strip("-") or "sender"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{use_case}_{slug_name}.txt"
    path = os.path.join("output", filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(email_text + "\n")
    return path


def save_email_to_markdown(email_text: str, use_case: str, sender_name: str) -> str:
    os.makedirs("output", exist_ok=True)
    slug_name = re.sub(r"[^a-z0-9]+", "-", sender_name.lower()).strip("-") or "sender"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{use_case}_{slug_name}.md"
    path = os.path.join("output", filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Generated Cold Email\n\n")
        f.write("```\n")
        f.write(email_text + "\n")
        f.write("```\n")
    return path


def save_email_to_json(email_text: str, data: dict[str, str]) -> str:
    os.makedirs("output", exist_ok=True)
    slug_name = re.sub(r"[^a-z0-9]+", "-", data["sender_name"].lower()).strip("-") or "sender"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{data['use_case']}_{slug_name}.json"
    path = os.path.join("output", filename)
    payload = {
        "metadata": {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "email_type": data["email_type"],
            "use_case": data["use_case"],
            "tone": data["tone"],
        },
        "input": data,
        "output_email": email_text,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return path


def copy_to_clipboard(text: str) -> bool:
    try:
        subprocess.run(["clip"], input=text, text=True, check=True, shell=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def rewrite_with_ai(email_text: str, tone: str) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        print("AI rewrite skipped: OPENAI_API_KEY is not set.")
        return None

    prompt = (
        "Rewrite the cold email below for clarity and strong personalization without changing facts. "
        f"Keep the same intent and tone: {tone}. Keep subject line and under 170 words.\n\n"
        f"{email_text}"
    )

    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are an expert cold email writer."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }

    req = request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=30) as response:
            response_data = json.loads(response.read().decode("utf-8"))
            return response_data["choices"][0]["message"]["content"].strip()
    except (error.URLError, error.HTTPError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as exc:
        print(f"AI rewrite failed: {exc}")
        return None


def generate_email(data: dict[str, str]) -> str:
    if data["email_type"] == "formal":
        email = formal_email(data)
    else:
        email = informal_email(data)

    email = apply_tone(email, data["tone"])
    email = apply_use_case_details(email, data)
    email = add_optional_context(email, data["additional_context"])
    return email


def load_batch_rows(csv_path: str) -> list[dict[str, str]]:
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows: list[dict[str, str]] = []
        for idx, row in enumerate(reader, start=2):
            cleaned = {str(k).strip(): (v or "").strip() for k, v in row.items() if k is not None}
            if not cleaned:
                continue
            required = [
                "email_type",
                "use_case",
                "sender_name",
                "sender_role",
                "sender_company",
                "sender_contact",
                "recipient_role",
                "recipient_company",
                "purpose",
                "value_proposition",
                "call_to_action",
                "tone",
            ]
            missing = [field for field in required if not cleaned.get(field)]
            if missing:
                raise ValueError(f"CSV row {idx} missing required fields: {', '.join(missing)}")
            cleaned.setdefault("recipient_name", "")
            cleaned.setdefault("additional_context", "")
            rows.append(cleaned)
        return rows


def run_batch_mode() -> None:
    print("\n=== Batch Mode (CSV) ===")
    print(
        "Required CSV columns: "
        "email_type,use_case,sender_name,sender_role,sender_company,sender_contact,"
        "recipient_name,recipient_role,recipient_company,purpose,value_proposition,"
        "call_to_action,tone,additional_context"
    )
    csv_path = ask_non_empty("Enter CSV file path: ")
    if not os.path.isfile(csv_path):
        print("CSV file not found.")
        return

    try:
        rows = load_batch_rows(csv_path)
    except (OSError, ValueError) as exc:
        print(f"Could not process CSV: {exc}")
        return

    if not rows:
        print("No valid rows found in CSV.")
        return

    os.makedirs("output", exist_ok=True)
    saved_files: list[str] = []
    for row in rows:
        email = generate_email(row)
        txt_path = save_email_to_file(email, row["use_case"], row["sender_name"])
        saved_files.append(txt_path)

    print(f"\nGenerated {len(saved_files)} emails.")
    for path in saved_files:
        print(f"- {path}")


def main() -> None:
    if ask_yes_no("Do you want to run in batch CSV mode?"):
        run_batch_mode()
        return

    data = collect_email_data()
    email = generate_email(data)

    if ask_yes_no("Do you want AI-assisted rewriting?"):
        rewritten = rewrite_with_ai(email, data["tone"])
        if rewritten:
            email = rewritten

    print("\n=== Generated Cold Mail ===\n")
    print(email)

    if ask_yes_no("Do you want to copy this email to clipboard?"):
        if copy_to_clipboard(email):
            print("Copied to clipboard.")
        else:
            print("Could not copy to clipboard on this system.")

    if ask_yes_no("Do you want to save this email?"):
        formats = ask_multichoice("Choose output format(s)", ["txt", "md", "json"])
        for fmt in formats:
            if fmt == "txt":
                saved_path = save_email_to_file(email, data["use_case"], data["sender_name"])
            elif fmt == "md":
                saved_path = save_email_to_markdown(email, data["use_case"], data["sender_name"])
            else:
                saved_path = save_email_to_json(email, data)
            print(f"Saved {fmt}: {saved_path}")

    print("\nTip: Copy this into your email client and personalize one line before sending.\n")


if __name__ == "__main__":
    main()
