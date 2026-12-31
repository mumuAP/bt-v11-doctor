from typing import Any, Optional, Union
from pydantic import BaseModel
# Synthetic scaffold. Review types, defaults and validation before use.

class EchoModel(BaseModel):
    text: str
