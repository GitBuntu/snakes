import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

topics = ["Python scripting", "LLM evaluation", "robotics", "data analysis", "machine learning", "deep learning", "computer vision", "natural language processing", "reinforcement learning", "cloud computing", "software engineering principles", "version control with Git", "unit testing and debugging", "API development and integration", "database management", "web development basics", "cybersecurity fundamentals", "networking concepts", "operating systems fundamentals", "performance optimization techniques"]
logger.info(
    "Here are some topics you can explore in your learning journey: %s",
    ", ".join(topics),
)
logger.info(
    "I recommend starting with %s as it provides a solid foundation for many other topics.",
    topics[0],
)

project_ideas = {
    "Python scripting": "Create a script to automate a repetitive task.",
    "LLM evaluation": "Design and implement a system to compare responses from different language models.",
    "robotics": "Develop a simple robot control system using Python.",
    "data analysis": "Analyze a dataset to extract meaningful insights.",
    "machine learning": "Build a simple machine learning model to predict outcomes.",
    "deep learning": "Implement a neural network for image classification.",
    "computer vision": "Create an application to detect objects in images.",
    "natural language processing": "Build a chatbot that can understand and respond to user queries.",
    "reinforcement learning": "Develop an agent that can learn to play a game through trial and error.",
    "cloud computing": "Deploy an application on a cloud platform like AWS or Azure.",
    "software engineering principles": "Design and implement a well-structured software system.",
    "version control with Git": "Manage and collaborate on code changes using Git.",
    "unit testing and debugging": "Write tests for your code and fix any bugs you find.",
    "API development and integration": "Create and consume RESTful APIs.",
    "database management": "Design and implement a database schema for your application.",
    "web development basics": "Build a simple web application using HTML, CSS, and JavaScript.",
    "cybersecurity fundamentals": "Learn about common security threats and how to mitigate them.",
    "networking concepts": "Understand how networks work and how to troubleshoot connectivity issues.",
    "operating systems fundamentals": "Learn about the core components of operating systems.",
    "performance optimization techniques": "Improve the performance of your applications."
}

topic = input("Which topic would you like to explore further? ")
if topic in project_ideas:
    logger.info(
        "Great choice! Here's a project idea for %s: %s",
        topic,
        project_ideas[topic],
    )
else:
    logger.warning(
        "Topic is not in the list. Choose a topic from the provided list "
        "to get a project idea."
    )
    