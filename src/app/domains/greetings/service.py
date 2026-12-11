from pydantic import BaseModel


class Greeting(BaseModel):
    greeting: str


def greet(name: str) -> Greeting:
    return Greeting(greeting=f"Hello, {name}!")
