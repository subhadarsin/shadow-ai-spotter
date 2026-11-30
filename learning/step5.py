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

# 3. Counters
total = 0
ai_count = 0
shadow_count = 0

# 4. Read the log, row by row
with open("data/sample_logs.csv") as f:
    reader = csv.DictReader(f)
    for row in reader:
        total = total + 1
        service = find_service(row["domain"])

        if service:
            ai_count = ai_count + 1

            if service["sanctioned"]:
                status = "approved"
            else:
                status = "SHADOW AI"
                shadow_count = shadow_count + 1

            note = ""
            if int(row["bytes_out"]) > 1000000:
                note = " | BIG UPLOAD"

            print(row["user"], "|", row["domain"], "|", service["name"], "|", status + note)

# 5. Summary
print()
print("Total log lines:", total)
print("AI requests:", ai_count)
print("Shadow AI requests:", shadow_count)