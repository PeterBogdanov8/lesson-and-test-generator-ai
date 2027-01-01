from pydantic import BaseModel, Field
from .slide import Slide

class Presentation(BaseModel):
    title: str = Field(description="The topic for the chapter.")
    slides: list[Slide] = Field(description="Sequentially ordered slides for the presentation.")