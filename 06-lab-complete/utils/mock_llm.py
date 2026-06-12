"""
Mock LLM shared by the lab examples.
No real API key is required; responses are deterministic enough for deployment tests.
"""
import random
import time


MOCK_RESPONSES = {
    "default": [
        "Day 12 production agent is running with a mock LLM response.",
        "The agent received your question and returned a mock production response.",
        "This mock answer lets the lab focus on deployment, scaling, and reliability.",
    ],
    "docker": [
        "Docker packages the app and dependencies so the same image can run across environments."
    ],
    "deploy": [
        "Deployment moves the app from local development to a server or cloud platform."
    ],
    "health": [
        "Health checks tell the platform whether the container process is alive."
    ],
}


def ask(question: str, delay: float = 0.1) -> str:
    time.sleep(delay + random.uniform(0, 0.05))

    question_lower = question.lower()
    for keyword, responses in MOCK_RESPONSES.items():
        if keyword in question_lower:
            return random.choice(responses)

    return random.choice(MOCK_RESPONSES["default"])


def ask_stream(question: str):
    response = ask(question)
    for word in response.split():
        time.sleep(0.05)
        yield word + " "
