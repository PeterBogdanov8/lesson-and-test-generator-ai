from pydantic import BaseModel, Field

class Slide(BaseModel):
    title: str = Field(description="A clear title of the slide")
    bullet_points: list[str] = Field(description="2 to 4 important bullet points or formulas. Keep them concise and clear.")
    speaker_notes: str = Field(description="Speaker notes for providing guidance to the presenter/teacher")