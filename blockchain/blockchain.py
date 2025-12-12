from pydantic import BaseModel, field_validator, computed_field
import time


class Transaction(BaseModel):
    type: 0 | 1 | 2
    nounce: int
    from_id: int
    to_id: int
    amount: int

    @field_validator("nounce", mode="before")
    def validate_nounce(cls, value):
        if value < 0:
            raise ValueError("The user nounce must be more than 0")
        return abs(value)

    @field_validator("type", mode="before")
    def validate_type(cls, value):
        if value < 0 or value > 2:
            raise ValueError("The type field must be a number between 0 and 2")
        return value

    @field_validator("amount", mode="before")
    def validate_amount(cls, value):
        if value < 0:
            raise ValueError("The transfer amount must be more than 0")
        return abs(value)

    @computed_field
    def timestamp(self) -> float:
        return time.time()

    def get_dict(self) -> dict:
        return self.__dict__


if __name__ == "__main__":
    a = Transaction(type=0, from_id=8592498, to_id=45387, amount=45, nounce=4)
    print(a.get_dict())
