import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

name = input("What is your name? ")
logger.info("Hello, %s! Welcome to JustPython.", name)
topic = input("What topic are you interested in learning about today? ")
logger.info(
    "Great! %s is a fascinating subject. Let's dive in and explore it together!",
    topic,
)
years = input("How many years of experience do you have in programming? ")
try:
    years = int(years)
    if years < 1:
        logger.info("That's okay! Everyone starts somewhere. Let's learn together.")
    elif years < 5:
        logger.info("Awesome! You have some experience. Let's build on that.")
    else:
        logger.info(
            "Impressive! You have a solid foundation. Let's take it to the next "
            "level. In %s years, you'll be a programming expert!",
            years + 5,
        )
except ValueError:
    logger.warning(
        "Invalid years of experience. No worries! Let's focus on learning together."
    )
