import os
import json
from pathlib import Path

from app.ingestion.loader import load_file
from app.utils.processed_store import ProcessedStore
from app.utils.case_extractor import CaseExtractor


class IngestionPipeline:
    def __init__(self, llm=None):
        self.processed_store = ProcessedStore()

        # optional:
        # if you want LLM-based cleanup/structuring
        self.extractor = CaseExtractor(llm) if llm else None

    def ingest(self, file_path: str, doc_id: str):
        try:
            file_name = Path(file_path).name

            print(f"📥 Processing file: {file_name}")

            # ----------------------------------
            # Load raw content
            # ----------------------------------
            content = load_file(file_path)

            extracted_text = []

            if isinstance(content, list):
                # PDF pages
                for page in content:
                    if page["text"].strip():
                        extracted_text.append({
                            "page": page["page"],
                            "text": page["text"]
                        })
            else:
                if content.strip():
                    extracted_text.append({
                        "text": content
                    })

            if not extracted_text:
                print(f"⚠️ No content extracted from {file_name}")
                return {
                    "status": "error",
                    "message": "No content extracted"
                }

            # ----------------------------------
            # Optional LLM structuring
            # ----------------------------------
            structured_output = extracted_text

            if self.extractor:
                try:
                    structured_output = self.extractor.extract(
                        extracted_text
                    )
                except Exception as e:
                    print(
                        f"⚠️ Case extraction failed: {str(e)}"
                    )
                    structured_output = extracted_text

            # ----------------------------------
            # Save processed JSON
            # ----------------------------------
            saved_path = self.processed_store.save(
                doc_id=doc_id,
                data={
                    "doc_id": doc_id,
                    "file_name": file_name,
                    "content": structured_output
                }
            )

            print(f"✅ Processed file saved: {saved_path}")

            return {
                "status": "success",
                "doc_id": doc_id,
                "file_name": file_name,
                "processed_path": saved_path
            }

        except Exception as e:
            print(f"❌ Ingestion error: {str(e)}")

            return {
                "status": "error",
                "message": str(e)
            }