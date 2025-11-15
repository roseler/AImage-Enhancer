from pydantic import BaseModel, Field

class EnhanceOptions(BaseModel):
    scale: int = Field(default=4, ge=2, le=4)

class EnhanceResponse(BaseModel):
    id: str
    input_url: str
    output_url: str
    scale: int