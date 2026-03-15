from enum import Enum


class ComplaintReason(str, Enum):
    INAPPROPRIATE_PHOTO = "inappropriate_photo"
    OFFENSIVE_BEHAVIOR = "offensive_behavior"
    SPAM = "spam"
    FAKE_PROFILE = "fake_profile"
    OTHER = "other"
