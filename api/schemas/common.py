from pydantic import BaseModel, ConfigDict


class RequestModel(BaseModel):
    """Base for request bodies: trims stray whitespace from strings."""
    model_config = ConfigDict(str_strip_whitespace=True)


class ResponseModel(BaseModel):
    """Base for responses: lets FastAPI build them straight from SQLAlchemy objects."""
    model_config = ConfigDict(from_attributes=True)


def normalize_choice(value, choices):
    """Case-insensitive match against a fixed list, e.g. 'delivery' -> 'Delivery'."""
    if isinstance(value, str):
        cleaned = " ".join(value.split()).lower()
        for choice in choices:
            if cleaned == choice.lower():
                return choice
    return value
