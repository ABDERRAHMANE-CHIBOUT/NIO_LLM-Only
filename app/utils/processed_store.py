import os
import json


class ProcessedStore:
    def __init__(self):
        self.base_dir = "data/processed"
        os.makedirs(self.base_dir, exist_ok=True)

    def save(self, doc_id, data):
        path = os.path.join(
            self.base_dir,
            f"{doc_id}.json"
        )

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(
                data,
                f,
                indent=2,
                ensure_ascii=False
            )

        return path

    def load(self, doc_id):
        path = os.path.join(
            self.base_dir,
            f"{doc_id}.json"
        )

        if not os.path.exists(path):
            return None

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as f:
            return json.load(f)