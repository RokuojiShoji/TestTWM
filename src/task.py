from dataclasses import dataclass

@dataclass
class Task:
    user: str
    time: str
    action: str
    parameters: dict
