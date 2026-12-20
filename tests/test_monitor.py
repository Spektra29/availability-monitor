from src.monitor.config import load_config

config = load_config()

print("Check interval:", config.check_interval)
print("Timeout:", config.timeout)
print("Failure threshold:", config.failure_threshold)

for endpoint in config.endpoints:
    print(endpoint.name, endpoint.url)