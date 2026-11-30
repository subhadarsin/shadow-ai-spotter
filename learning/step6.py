import csv
import yaml

# 1. Load the catalog
with open("data/ai_services.yaml") as f:
    services = yaml.safe_load(f)["services"]

# 2. The guard from Step 4
def find_service(domain):
    domain = domain.lower().strip()
    for service in services:
        for listed in service["domains"]:
            if domain == listed or domain.endswith("." + listed):
                return service
    return None

# 3. The scoring function
RISK_POINTS = {"low": 1, "medium": 2, "high": 3}

def calculate_score(service, bytes_out, hour):
    if service["sanctioned"]:
        return 0
    score = RISK_POINTS[service["risk"]]
    if bytes_out > 1000000:
        score = score + 2
    if hour < 7 or hour >= 20:
        score = score + 1
    return score

# 4. Read the log and score every AI event
user_scores = {}

with open("data/sample_logs.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        service = find_service(row["domain"])
        if service:
            hour = int(row["timestamp"][11:13])
            bytes_out = int(row["bytes_out"])
            score = calculate_score(service, bytes_out, hour)

            user_scores[row["user"]] = user_scores.get(row["user"], 0) + score

            print(row["user"], "|", service["name"], "| hour", hour, "| score", score)

# 5. Leaderboard: riskiest users first
print()
print("RISKIEST USERS")
ranked = sorted(user_scores.items(), key=lambda item: item[1], reverse=True)
for user, total in ranked:
    print(user, "-", total)