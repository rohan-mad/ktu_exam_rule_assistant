import json
import re
from pathlib import Path

from pypdf import PdfReader

data_dir = Path(__file__).parent / "data"
pdf_path = data_dir / "B.tech_regulation2019.pdf"
reader = PdfReader(pdf_path)

records = []
current = None

for page_number, page in enumerate(reader.pages, start=1):
    for raw_line in (page.extract_text() or "").splitlines():
        line = raw_line.strip()

        # Skip blank lines and standalone page numbers.
        if not line or line.isdigit():
            continue

        # Section 14 has its own heading and different grace-mark rules.
        if re.match(r"^14\.\s*Grace\s+Marks", line, re.IGNORECASE):
            current = None
            break

        # Capture the rule ID and any text that follows it on this line.
        match = re.match(r"^(R13\.\d+)\b\s*(.*)", line)
        if match:
            current = {
                "rule_id": match.group(1),
                "section": "Grace marks for sports and arts competitions",
                "text": match.group(2),
                "source": pdf_path.name,
                "page_start": page_number,
                "page_end": page_number,
            }
            records.append(current)
        elif current is not None:
            # This line continues the current rule, possibly on a new page.
            current["text"] = (current["text"] + " " + line).strip()
            current["page_end"] = page_number

if not records:
    raise ValueError("No section 13 rules were found. Check the PDF before saving.")

output_path = data_dir / "grace_rules.json"
output_path.write_text(json.dumps(records, indent=2), encoding="utf-8")

print(f"Saved {len(records)} rules to {output_path.name}")
print("First rule:", records[0]["rule_id"])
print("Last rule:", records[-1]["rule_id"])