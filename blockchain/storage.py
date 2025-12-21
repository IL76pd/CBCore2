from tinydb import TinyDB, Query


class BlockchainStorage:
    def __init__(self, filepath: str, cache_size: int) -> None:
        self.client = TinyDB(filepath)
        self.bc_table = self.client.table("blockchain", cache_size=cache_size)
        self.st_table = self.client.table("global_state", cache_size=cache_size)
        self.mt_table = self.client.table("metadata", cache_size=cache_size)
        self.query = Query()

    def save_block(self, data: dict) -> int:
        return self.bc_table.insert(data)

    def get_chain(self) -> list[dict]:
        return self.bc_table.all()

    def get_block_by(self, key: str, value: any) -> list[dict]:
        return self.bc_table.search(self.query[key] == value)

    def get_state(self) -> list[dict]:
        return self.st_table.all()


if __name__ == "__main__":
    db = BlockchainStorage()
    print(db.get_block_by("lodl", 14))
