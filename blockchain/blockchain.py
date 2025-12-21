from pydantic import BaseModel, computed_field, Field
from time import time
from hashlib import sha256
from storage import BlockchainStorage
import json


class Transaction(BaseModel):
    """Transaction object\n
    Types:\n
    0. Currency transfer
    1. Token create
    2. NFT create
    3. NFT transfer
    """

    type: int = Field(ge=0, le=3)
    nounce: int = Field(ge=0)
    from_id: int
    to_id: int | None
    amount: int | None = Field(gt=0)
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
    validator_tg_id: int = Field(gt=0)
    tx: list[Transaction] = Field(min_length=1)

    @computed_field
    @property
    def block_hash(self) -> str:
        data = self.model_dump(
            exclude={"block_hash"},
            exclude_unset=False,
            exclude_defaults=False,
            mode="json",
        )
        canonical = json.dumps(data, sort_keys=True, separators=(",", ":"))
        return sha256(canonical.encode()).hexdigest()


class EOA(BaseModel):
    tg_id: int = Field(gt=0)
    balances: dict[str, int] = Field(default_factory=dict)
    nounce: int = Field(ge=0)

    @property
    def CBC_balance(self) -> int:
        return self.balances.get("CBC", 0)

    def set_balance(self, asset: str, amount: int):
        if amount < 0:
            raise ValueError("Balance cannot be negative")
        self.balances[asset] = amount


class Blockchain:
    def __init__(
        self,
        filepath: str = "./data/blockchain.json",
        cache_size: int = 150,
        pool_size: int = 2,
    ) -> None:
        self.db = BlockchainStorage(filepath=filepath, cache_size=cache_size)
        self.chain: list[Block] = []
        self.tx_pool: list[Transaction] = []
        self.state: dict[int, EOA] = {}
        self.pool_size = pool_size

    def load_data(self) -> None:
        self.chain = [Block(**block) for block in self.db.get_chain()]
        self.state = {eoa.tg_id: eoa for eoa in (EOA(**e) for e in self.db.get_state())}

    def get_eoa_by_id(self, tg_id: int) -> EOA | None:
        return self.state.get(tg_id)

    def validate_transaction(self, tx: Transaction) -> bool:
        sender = self.get_eoa_by_id(tx.from_id)

        if sender is None:
            return False

        if sender.nounce != tx.nounce:
            return False

        gas_cost = tx.gas_limit * tx.gas_price
        if sender.CBC_balance < gas_cost:
            return False

        match tx.type:
            case 0:
                if tx.to_id is None or tx.amount is None:
                    return False

                if tx.asset.lower() == "cbc":
                    if sender.CBC_balance < gas_cost + tx.amount:
                        return False
                else:
                    asset_balance = getattr(sender, "balances", {}).get(tx.asset, 0)
                    if asset_balance < tx.amount:
                        return False
            case 1:
                if tx.amount is None:
                    return False

        return True

    def add_transaction(self, tx: Transaction) -> int:
        if len(self.tx_pool) < self.pool_size:
            ...


if __name__ == "__main__":
    t = Transaction(
        type=0,
        nounce=2,
        from_id=303453,
        to_id=4545435,
        amount=45,
        asset="CBC",
        gas_limit=2000,
        gas_price=67,
        data="gdfgsdfgdfgdg",
    )

    b = Block(index=0, parent_hash="ffsfesf", state_hash="fefesf", tx=[t])

    bc = Blockchain()
    bc.save_block(b)
    bc.load_chain()
    print(bc.chain)
