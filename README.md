# B2B Lead Enrichment & Sales Qualification Template

[![Run on Apify](https://img.shields.io/badge/Run%20on-Apify%20Store-00C2FF?style=for-the-badge)](https://apify.com/llogicalpha/b2b-web-auditor)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B%20(Zero%20Deps)-3776AB?style=for-the-badge)](#python-quick-start)
[![n8n Ready](https://img.shields.io/badge/n8n-Workflow%20Included-EA4B71?style=for-the-badge)](#n8n-workflow-quick-start)

Ready-to-use **n8n workflow** and **zero-dependency Python script** to automate B2B website enrichment and technical sales qualification using **[B2B Website Enricher & Sales Auditor](https://apify.com/llogicalpha/b2b-web-auditor)** on Apify (from `$1.50 / 1,000 domains`).

Designed as the direct next step after **Google Maps Scraper**: pass a domain list or an Apify `datasetId` and get clean emails, phones, WhatsApp links, social profiles, tech stack, ad pixels, SEO basics, and filter-ready `salesSignals` without headless browser overhead.

## Python Quick Start

Requires Python 3.10+ (standard library only, no `pip install`).

    cp .env.example .env
    # Add your APIFY_TOKEN to .env
    python3 enrich_leads.py --domains domains.example.txt --out leads.csv

Chain directly with a **Google Maps Scraper** dataset and filter hot prospects:

    python3 enrich_leads.py \
      --dataset-id YOUR_MAPS_DATASET_ID \
      --signal ACTIVE_AD_SPENDER \
      --signal NO_WHATSAPP \
      --out hot_leads.csv

## n8n Workflow Quick Start

1. Import **`n8n_workflow_b2b_enrichment.json`** into n8n.
2. Set `APIFY_TOKEN` as an n8n environment variable (or replace `YOUR_APIFY_API_TOKEN` inside the HTTP Request node).
3. Pass either `"urls"` or a `"datasetId"` from Google Maps Scraper in the JSON body.
4. Connect **Format for CRM / Sheets** to Google Sheets, HubSpot, Pipedrive, or Telegram/Slack.

## Actionable `salesSignals`

| Category | Signals | Typical Pitch Angle |
| :--- | :--- | :--- |
| **Paid Ads & Analytics** | `ACTIVE_AD_SPENDER`, `HAS_META_PIXEL`, `HAS_GOOGLE_ADS`, `NO_ANALYTICS_DETECTED` | Businesses paying for traffic with tracking/conversion gaps |
| **Lead Capture Gaps** | `NO_WHATSAPP`, `NO_LIVE_CHAT`, `NO_EMAIL_FOUND` | AI chatbots, WhatsApp automation, CRO |
| **Technical & SEO** | `NO_SSL`, `SLOW_RESPONSE`, `NOT_MOBILE_FRIENDLY`, `MISSING_META_DESCRIPTION`, `MISSING_H1` | Web redesign, technical SEO audits |

## Links

* **Apify Actor:** [https://apify.com/llogicalpha/b2b-web-auditor](https://apify.com/llogicalpha/b2b-web-auditor)
* **Built by:** [Llogicalpha](https://llogicalpha.homes)
