import json
from hashlib import sha256
from time import time
from storage import BlockchainStorage
from config import CBC_INITIAL_AMOUNT, CREATOR_ID


class Transaction:
    """
    Transaction template
    """

    def to_dict(self) -> dict:
        """Returns transaction dict"""
        return self.__dict__

    def hash(self) -> str:
        """Returns transaction hash"""
        return sha256(json.dumps(self.to_dict(), sort_keys=True).encode()).hexdigest()


class Transfer(Transaction):
    def __init__(self, from_id: int, to_id: int, amount: float, token_id: str) -> None:
        self.type = "transfer"
        self.from_id = from_id
        self.to_id = to_id
        self.amount = amount
        self.token_id = token_id
        self.timestamp = time()


class CreateToken(Transaction):
    def __init__(
        self, creator_id: int, token_id: str, name: str, initial_amount: int
    ) -> None:
        self.type = "create_asset"
        self.creator_id = creator_id
        self.name = name
        self.token_id = token_id
        self.initial_amount = initial_amount
        self.timestamp = time()


class Block:
    def __init__(
        self,
        index: int,
        previous_hash: str,
        transactions: list[Transfer | CreateToken],
        proof: int,
    ) -> None:
        self.index = index
        self.timestamp = time()
        self.previous_hash = previous_hash
        self.transactions = transactions
        self.proof = proof
        self.hash = ""
        self.hash = self.calculate_hash()

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "proof": self.proof,
            "hash": self.hash,
        }

    def calculate_hash(self) -> str:
        block_str = json.dumps(self.to_dict(), sort_keys=True).encode()
        return sha256(block_str).hexdigest()


class BlockchainClient:
    def __init__(self) -> None:
        self.storage = BlockchainStorage()
        self.chain = [Block]
        self.current_transactions = [CreateToken | Transfer]
        self.load_chain()
        self.create_genesis_block()

    def create_genesis_block(self) -> None:
        if len(self.chain) == 0:
            tx = CreateToken(CREATOR_ID, "CBC", "CobyaCoin", CBC_INITIAL_AMOUNT)
            block = Block(0, "2009", [tx], 0)
            self.chain.append(block.to_dict())

    def load_chain(self) -> None:
        self.chain = self.storage.get_chain()

    def add_transaction(self, tx: Transfer | CreateToken) -> None:
        self.current_transactions.append(tx)

    def create_block(self, tx_per_block: int, proof: int) -> int | None:
        if len(self.current_transactions) >= tx_per_block:
            block = Block(
                self.chain[-1]["index"] + 1,
                self.chain[-1]["hash"],
                self.current_transactions,
                proof,
            )
            self.chain.append(block.to_dict)
            self.current_transactions = []
            self.storage.save_data(block.to_dict)
            return block.index
        else:
            return None


if __name__ == "__main__":
    bc = BlockchainClient()
    bc.add_transaction(Transfer(24143242, 2435345, 45, "CBC"))
    bc.create_block(1, 4143242)
