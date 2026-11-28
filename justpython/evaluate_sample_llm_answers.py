import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

test_cases = [
    {
        "prompt": "What is 2 + 2?",
        "expected_text": "4",
        "response": "2 + 2 equals 4.",
    },
    {
        "prompt": "Name one Python collection.",
        "expected_text": "list",
        "response": "A list is a Python collection.",
    },
]

passed = 0

for case in test_cases:
    matches = case["expected_text"].lower() in case["response"].lower()
    result = "PASS" if matches else "FAIL"
    if matches:
        logger.info("%s: %s", result, case["prompt"])
    else:
        logger.error("%s: %s", result, case["prompt"])
    passed += matches

logger.info("Passed %s/%s checks.", passed, len(test_cases))
