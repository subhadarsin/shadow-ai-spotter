## 👋 About this project

Hi, I'm **Subhadarsini Panda**. I started this project with **zero Python and no LLM
knowledge**, and built it step by step to learn **AI usage security**.

What I learned while building it:
- How Shadow AI creates data-leak risk for organizations
- How to match network log domains against an AI service catalog
- How lookalike domains (`notclaude.ai`, `claude.ai.evil.com`) can fool weak detection
- How to write a risk-scoring model and automated tests

📫 Connect with me: [LinkedIn] · 

# shadow-ai-spotter

A small tool that finds **Shadow AI**: employees using AI services
(ChatGPT, Claude, Gemini, ...) that the company has not approved.
It reads network logs, matches them against a catalog of AI services,
scores the risk of each event, and shows the results in a dashboard.

> Built as a learning project for AI usage security. It uses **synthetic data only**.

## Why it matters

When someone pastes customer data or source code into an unapproved
chatbot, the company loses control of that data. You cannot protect
against what you cannot see, so the first step is visibility.

## How it works

```
log file (CSV) -> match domains to AI catalog -> risk score -> dashboard
```

1. `data/ai_services.yaml` lists known AI services, their risk level,
   whether they are approved, and their domains.
2. Each log line's domain is matched exactly or as a subdomain
   (`www.claude.ai` matches, `notclaude.ai` and `claude.ai.evil.com` do not).
3. Each event gets a risk score.

| Warning sign | Points |
|---|---|
| Service risk low / medium / high | 1 / 2 / 3 |
| More than 1 MB sent out | +2 |
| Outside work hours (before 07:00 or from 20:00) | +1 |
| Approved service | score is 0 |

## Screenshot

![Dashboard](docs/dashboard.png)

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
python -m pytest
```

## Limitations

- Matches only domains in the catalog. New AI tools are missed until added.
- VPNs, encrypted DNS, and personal devices are invisible to it.
- The score is a simple rule set, not a measurement of real harm.
- Uses fake logs. Real logs need a parser for the format (Squid, Pi-hole, Zeek).

## Privacy and legal note

Real network logs identify individuals. Monitoring employees requires
authorization, transparency, and a legal basis (for example under GDPR in
the EU). Never commit real logs to a public repository.

## Ideas for next steps

- Read real proxy or DNS log formats
- Alerts for high scores
- Map findings to the OWASP Top 10 for LLM Applications
- Export an HTML report

## License

MIT


<p align="center">
  <img src="https://img.shields.io/badge/AI%20Security-Shadow%20AI%20Detection-red" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" />
  <img src="https://img.shields.io/badge/Tests-7%20passing-brightgreen" />
  <img src="https://img.shields.io/badge/Data-Synthetic%20only-lightgrey" />
</p>