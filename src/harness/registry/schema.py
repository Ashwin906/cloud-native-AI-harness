from pydantic import BaseModel, Field

class Blueprint(BaseModel):
    id: str
    model: str
    system_prompt: str
    allowed_tools: list[str] = Field(default_factory=list)
    hitl_tools: list[str] = Field(default_factory=list)
    max_steps: int = 5
    