# Cold Mail Generator (Python)

This project creates a **cold email generator** that asks the user for all necessary inputs and then produces a polished mail.

It supports:

- Formal or informal email style
- Use-case templates: `job`, `sales`, `collaboration`, `general`
- Sender and recipient details
- Role-based context
- Purpose and value proposition
- Call to action
- Tone preference (professional/friendly/confident/neutral)
- Optional additional context
- Optional AI-assisted rewrite
- Optional save-to-file (`.txt`) in `output/`
- Copy generated email to clipboard
- Save in multiple formats: `.txt`, `.md`, `.json`
- Batch generation from CSV (multiple recipients)

## Run

1. Open terminal in this folder:

```bash
cd cold_mail_project
```

2. Run:

```bash
python main.py
```

3. Answer the prompts and the script will print a ready-to-use email.

## Optional AI rewrite

If you want the script to improve wording with AI, set your OpenAI key first:

PowerShell:

```powershell
$env:OPENAI_API_KEY="your_api_key_here"
```

Then run `python main.py` and choose `yes` when it asks for AI-assisted rewriting.

## Batch mode (CSV)

When the script starts, choose `yes` for batch CSV mode.

Required CSV columns:

`email_type,use_case,sender_name,sender_role,sender_company,sender_contact,recipient_name,recipient_role,recipient_company,purpose,value_proposition,call_to_action,tone,additional_context`

Example row:

```csv
formal,job,Alex Doe,Software Engineer,Acme,alex@example.com,Sam Lee,Hiring Manager,TechCorp,job opportunities,I have 4+ years in backend systems and shipped scalable APIs.,Could we schedule a quick 15-minute chat?,professional,Open to remote roles.
```

The script generates one output file per row in `output/`.

## Example inputs the script asks

- Is this formal or informal?
- Your name, role, company, contact
- Recipient name/role/company
- Why are you writing? (purpose)
- Why should they care? (value proposition)
- What action do you want? (CTA)
- Preferred tone
- Use-case (job/sales/collaboration/general)
- Whether to use AI rewrite
- Whether to copy output to clipboard
- Which output format(s) to save (`txt`, `md`, `json`)

## Notes

- Always personalize at least one line before sending.
- Keep value proposition specific and short.
