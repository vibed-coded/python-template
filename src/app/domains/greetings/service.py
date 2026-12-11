from pydantic import BaseModel

from app.domains.core.logger import get_logger

logger = get_logger(__name__)


class Greeting(BaseModel):
    greeting: str


def greet(name: str) -> Greeting:
    greeting = Greeting(greeting=f"Hello, {name}!")
    logger.info("Greeting generated", greeting=greeting.greeting)
    return greeting
