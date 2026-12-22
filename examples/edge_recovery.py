"""A watchdog simulation with bounded retries and backoff."""
from dataclasses import dataclass
@dataclass
class Watchdog:
    retry_limit: int = 3
    attempts: int = 0
    def observe(self, healthy: bool):
        if healthy:
            self.attempts = 0
            return {"action": "none", "delay_seconds": 0}
        if self.attempts >= self.retry_limit:
            return {"action": "escalate", "delay_seconds": 0}
        delay = 2 ** self.attempts
        self.attempts += 1
        return {"action": "restart", "delay_seconds": delay}
if __name__ == "__main__":
    w = Watchdog()
    for healthy in [True, False, False, False, False, True]: print(w.observe(healthy))
