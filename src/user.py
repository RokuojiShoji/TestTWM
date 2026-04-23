import threading
from dataclasses import dataclass, field
from typing import Dict, Optional

@dataclass
class User:
    username: str
    quota: int
    executed_count: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def can_execute(self) -> bool:
        with self.lock:
            return self.executed_count < self.quota

    def increment_execution(self):
        with self.lock:
            self.executed_count += 1

class UserManager:
    def __init__(self):
        self.users: Dict[str, User] = {}

    def add_user(self, user: User):
        self.users[user.username] = user

    def get_user(self, username: str) -> Optional[User]:
        return self.users.get(username)
