import uuid

from pydantic import BaseModel, Field


class OptionOut(BaseModel):
    id: str
    text: str


class ItemOut(BaseModel):
    id: str
    prompt: str
    options: list[OptionOut]


class AttemptOut(BaseModel):
    id: uuid.UUID
    status: str  # in_progress | completed | finished
    answered: int
    block_index: int  # 0'dan başlar
    max_blocks: int
    block_size: int


class NextOut(AttemptOut):
    items: list[ItemOut]  # geçerli bloğun henüz cevaplanmamış maddeleri; bitince boş


class AnswerIn(BaseModel):
    item_id: str = Field(min_length=1, max_length=64)
    option_id: str = Field(min_length=1, max_length=16)


class AnswersIn(BaseModel):
    answers: list[AnswerIn] = Field(min_length=1, max_length=20)


class SkillStat(BaseModel):
    skill: str
    correct: int
    total: int


class BlockStat(BaseModel):
    level: str
    correct: int
    total: int


class ResultOut(BaseModel):
    id: uuid.UUID
    status: str
    level: str
    ceiling_reached: bool
    blocks: list[BlockStat]
    skills: list[SkillStat]
