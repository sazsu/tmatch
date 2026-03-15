from enum import Enum


class SwipeDirection(str, Enum):
    LIKE = "like"
    DISLIKE = "dislike"
    SKIP = "skip"
