from pydantic import BaseModel, Field

class AiAskRequest(BaseModel):
    question : str = Field(
        min_length = 1,
        max_length = 4000,
        description = "Question to ask to the local Ai Model"
    )

class AiAskResponse(BaseModel):
    answer : str
