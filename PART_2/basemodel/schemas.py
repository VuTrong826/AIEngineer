from typing import List, Literal
from pydantic import BaseModel, Field

class ReviewAnalysis(BaseModel):
    sentiment : Literal["positive","negative","neutral"]
    rating : int = Field(ge =1 , le = 5)
    keywords : list[str]