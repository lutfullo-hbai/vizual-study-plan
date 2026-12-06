from pydantic import BaseModel


class GlossaryTermOut(BaseModel):
    slug: str
    locale: str
    term: str
    kid_definition: str
    formal_definition: str
