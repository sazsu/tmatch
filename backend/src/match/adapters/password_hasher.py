from bcrypt import checkpw, gensalt, hashpw

from match.modules.iam.application.ports.password_hasher import PasswordHasher


class BcryptPasswordHasher(PasswordHasher):
    def hash_password(self, raw_password: str) -> str:
        return hashpw(raw_password.encode(), gensalt()).decode()

    def check_password(self, raw: str, hashed: str) -> bool:
        return checkpw(raw.encode(), hashed.encode())
