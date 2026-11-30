import yaml

# 1. Load the catalog (same as Step 2)
with open("data/ai_services.yaml") as f:
    services = yaml.safe_load(f)["services"]

# 2. The "guard" function
def find_service(domain):
    for service in services:
        if domain in service["domains"]:
            return service
    return None

# 3. Test it with some websites
websites = ["claude.ai", "google.com", "chatgpt.com", "api.githubcopilot.com"]

for site in websites:
    result = find_service(site)
    if result:
        print(site, "-> AI service:", result["name"], "| approved:", result["sanctioned"])
    else:
        print(site, "-> not an AI service")