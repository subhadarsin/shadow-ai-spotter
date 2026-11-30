import yaml

# Open the file and read it
with open("data/ai_services.yaml") as f:
    data = yaml.safe_load(f)

# Get the list of services
services = data["services"]

# Go through each service and print it
for service in services:
    print(service["name"], "-", service["risk"], "-", service["vendor"])