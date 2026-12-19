
from src.monitor.config import load_config
from src.monitor.checker import check_endpoint

config = load_config()

for endpoint in config.endpoints:
    result = check_endpoint(endpoint, config.timeout)
    print(result)
