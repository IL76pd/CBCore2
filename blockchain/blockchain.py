from pydantic import BaseModel, field_validator, computed_field, Field
from time import time
from pymongo import MongoClient



class Transaction(BaseModel):
    type: int = Field(ge=0, le=3)
    nounce: int = Field(ge=0)
    from_id: int
    to_id: int | None
    amount: int | None = Field(ge=0)
    asset: str = Field(max_length=5)
    gas_limit: int = Field(gt=0)
    gas_price: int = Field(gt=0)
    data: str | None = Field(max_length=100)
    timestamp: float = Field(default_factory=lambda: time())

class Block(BaseModel):
    index: int = Field(ge=0)
    parent_hash: str = Field(max_length=32)
    state_hash: str = Field(max_length=32)
    timestamp: float = Field(default_factory=lambda: time())
    tx: list[Transaction] = Field(min_length=5)

# class Blockchain():
#     def __init__(self, ) -> None:



if __name__ == "__main__":
    t = Transaction(type=0, nounce=2, from_id=303453, to_id=4545435, amount=45, asset="CBC", gas_limit=2000, gas_price=67, data="gdfgsdfgdfgdg")
    print(t.model_dump())
    
