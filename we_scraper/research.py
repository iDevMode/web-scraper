"""Research marketing and design companies in Manchester via Perplexity."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from .perplexity import PerplexityError, query

SYSTEM_PROMPT = (
    "You are a market research assistant. Respond with accurate, verifiable "
    "information and prefer official company sources. Output ONLY valid JSON "
    "matching the schema requested by the user — no prose, no markdown fences."
)

USER_PROMPT = """\
Research notable marketing and design companies (creative agencies, branding
studios, digital marketing agencies, web design agencies) headquartered in or
with a primary office in Manchester, UK.

Return a JSON object with this exact shape:

{
  "companies": [
    {
      "name": "string",
      "category": "marketing | design | both",
      "website": "string (https URL) or null",
      "address": "string or null",
      "specialties": ["string", ...],
      "notable_clients": ["string", ...],
      "size_estimate": "string or null",
      "summary": "string (1-3 sentences)"
    }
  ]
}

Aim for 15-25 companies. Only include real, currently-operating firms.
"""


def extract_json(text: str) -> dict:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)
    return json.loads(text)


def run(output: Path, model: str) -> int:
    try:
        result = query(USER_PROMPT, system=SYSTEM_PROMPT, model=model)
    except PerplexityError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    try:
        parsed = extract_json(result.content)
    except json.JSONDecodeError as exc:
        print(f"error: model did not return valid JSON: {exc}", file=sys.stderr)
        print("--- raw content ---", file=sys.stderr)
        print(result.content, file=sys.stderr)
        return 2

    parsed["citations"] = result.citations
    output.write_text(json.dumps(parsed, indent=2))

    companies = parsed.get("companies", [])
    print(f"Saved {len(companies)} companies to {output}")
    for c in companies:
        print(f"  - {c.get('name')}  ({c.get('category')})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Research Manchester marketing & design firms via Perplexity."
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("manchester_companies.json"),
        help="Output JSON path (default: manchester_companies.json)",
    )
    parser.add_argument(
        "-m",
        "--model",
        default="sonar-pro",
        help="Perplexity model (default: sonar-pro)",
    )
    args = parser.parse_args(argv)
    return run(args.output, args.model)


if __name__ == "__main__":
    raise SystemExit(main())
