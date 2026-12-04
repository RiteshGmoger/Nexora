import hashlib
import hmac
import secrets
from collections import defaultdict, deque
from threading import Lock
from time import monotonic

import casbin


def student_policy():
    model = casbin.Model()
    model.load_model_from_text("""
[request_definition]
r = sub, obj, act
[policy_definition]
p = act
[policy_effect]
e = some(where (p.eft == allow))
[matchers]
m = r.sub == r.obj.user_id && r.act == p.act
""")
    policy = casbin.Enforcer(model)
    policy.add_policy("access")
    return policy


def password_hash(password: str):
    salt = secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return f"{salt}:{digest.hex()}"


def password_matches(password: str, encoded: str):
    salt, expected = encoded.split(":")
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1)
    return hmac.compare_digest(digest.hex(), expected)


def token_digest(value: str):
    return hashlib.sha256(value.encode()).hexdigest()


class RateLimit:
    def __init__(self, window: float = 60):
        self.window = window
        self.events = defaultdict(deque)
        self.lock = Lock()

    def allow(self, key: str, limit: int):
        with self.lock:
            cutoff = monotonic() - self.window
            if len(self.events) >= 4096:
                self.events = defaultdict(deque, {k: v for k, v in self.events.items() if v and v[-1] > cutoff})
                if len(self.events) >= 4096 and key not in self.events:
                    return False
            queue = self.events[key]
            while queue and queue[0] <= cutoff:
                queue.popleft()
            if len(queue) >= limit:
                return False
            queue.append(monotonic())
            return True
