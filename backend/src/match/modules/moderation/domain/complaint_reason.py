from enum import Enum, auto


class ComplaintReason(str, Enum):
    INAPPROPRIATE_PHOTO = auto()
    OFFENSIVE_BEHAVIOR = auto()
    SPAM = auto()
    FAKE_PROFILE = auto()
    OTHER = auto()
