import yaml

# 1. Load the catalog
with open("data/ai_services.yaml") as f:
    services = yaml.safe_load(f)["services"]

# 2. The smarter guard
def find_service(domain):
    domain = domain.lower().strip()          # clean the input
    for service in services:
        for listed in service["domains"]:
            if domain == listed or domain.endswith("." + listed):
                return service
    return None

# 3. Test it
websites = [
    "claude.ai",          # exact match
    "www.claude.ai",      # subdomain
    "APP.Claude.AI ",     # messy capitals and a space
    "notclaude.ai",       # lookalike, must NOT match
    "claude.ai.evil.com", # trick domain, must NOT match
    "google.com",         # normal website
]

for site in websites:
    result = find_service(site)
    if result:
        print(repr(site), "-> AI service:", result["name"])
    else:
        print(repr(site), "-> not an AI service")