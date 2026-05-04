import json
import os

from app.generation.prompt_template import build_chat_prompt



class ChatPipeline:
    def __init__(self, llm):
        self.llm = llm

        self.laws_path = "data/laws/laws.json"
        self.processed_dir = "data/raw"

    # -------------------------
    # MAIN PIPELINE
    # -------------------------
    def run(self, question, doc_ids=None, mode="chat"):

        print(f"🔥 MODE: {mode}")
        print(f"📄 DOC IDS: {doc_ids}")

        try:
            laws_data = self._load_laws()
            processed_docs = self._load_processed_docs(doc_ids)

            full_context = self._format_context(
                laws=laws_data,
                docs=processed_docs
            )

            prompt = build_chat_prompt(
                full_context=full_context,
                question=question
            )

            answer = self.llm.generate(prompt)

            return {
                "answer": answer,
                "mode": mode,
                "sources": doc_ids if doc_ids else ["laws.json"]
            }

        except Exception as e:
            return {
                "answer": f"⚠️ Pipeline Error: {str(e)}",
                "mode": "error",
                "sources": []
            }

    # -------------------------
    # LOAD LAWS
    # -------------------------
    def _load_laws(self):
        if not os.path.exists(self.laws_path):
            return {}

        with open(self.laws_path, "r", encoding="utf-8") as f:
            return json.load(f)

    # -------------------------
    # LOAD PROCESSED DOCS
    # -------------------------
    def _load_processed_docs(self, doc_ids):
        if not doc_ids:
            return []

        docs = []

        for doc_id in doc_ids:
            path = os.path.join(
                self.processed_dir,
                f"{doc_id}.json"
            )

            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    docs.append(json.load(f))

        return docs

    # -------------------------
    # FORMAT CONTEXT
    # -------------------------
    def _format_context(self, laws, docs):
        return f"""
                [LAWS]
                {self._safe_serialize(laws)}

                [DOCUMENTS]
                {self._safe_serialize(docs)}
                """

    # -------------------------
    # SAFE SERIALIZER
    # -------------------------
    def _safe_serialize(self, data):
        try:
            return json.dumps(
                data,
                indent=2,
                ensure_ascii=False
            )
        except Exception:
            return str(data)