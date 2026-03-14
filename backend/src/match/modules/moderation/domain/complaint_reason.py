from enum import Enum, auto


class ComplaintReason(str, Enum):
    NSFW = auto()
