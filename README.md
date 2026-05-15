# we_scraper

A small Python tool that uses the [Perplexity API](https://docs.perplexity.ai/)
to research marketing and design companies in Manchester, UK, and emits a
structured JSON file with names, websites, specialties, and citations.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configure

Set your Perplexity API key:

```bash
export PERPLEXITY_API_KEY=pplx-...
```

Or copy `.env.example` to `.env` and source it.

## Run

```bash
python -m we_scraper                           # writes manchester_companies.json
python -m we_scraper -o out.json -m sonar-pro  # custom output / model
```

## Output

```json
{
  "companies": [
    {
      "name": "Example Studio",
      "category": "design",
      "website": "https://example.com",
      "address": "Manchester, UK",
      "specialties": ["branding", "web design"],
      "notable_clients": ["..."],
      "size_estimate": "10-50",
      "summary": "..."
    }
  ],
  "citations": ["https://..."]
}
```

## Layout

- `we_scraper/perplexity.py` — minimal Perplexity chat completions client
- `we_scraper/research.py` — prompt + JSON extraction + CLI
- `we_scraper/__main__.py` — entrypoint so `python -m we_scraper` works
