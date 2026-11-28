import logging
import json
from urllib.request import urlopen

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

url = "https://jsonplaceholder.typicode.com/todos/1"

with urlopen(url, timeout=10) as response:
    todo = json.load(response)

logger.info("Task: %s", todo["title"])
logger.info("Completed: %s", todo["completed"])
