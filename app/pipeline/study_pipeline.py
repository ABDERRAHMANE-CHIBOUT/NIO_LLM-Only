import os
import json

from app.utils.document_manager import DocumentManager
from app.utils.case_extractor import CaseExtractor
from app.generation.study_prompt import build_study_prompt
from app.ingestion.loader import load_file


class StudyPipeline:

    def __init__(self, llm):
        self.llm = llm
        self.doc_manager = DocumentManager()
        self.extractor = CaseExtractor(llm)

        self.laws_path = "data/laws/laws.json"

    def run(self, doc_ids):

        try:
            print(f"📚 Running study mode for docs: {doc_ids}")

            # -------------------------
            # Load all selected documents
            # -------------------------
            all_docs_content = []

            for doc_id in doc_ids:
                doc = self.doc_manager.get_document(doc_id)

                if not doc:
                    print(f"⚠️ Document {doc_id} not found")
                    continue

                content = load_file(doc["path"])

                # PDF pages case
                if isinstance(content, list):
                    for page in content:
                        if page["text"].strip():
                            all_docs_content.append(
                                page["text"]
                            )

                # normal text/docx case
                else:
                    if content.strip():
                        all_docs_content.append(content)

            if not all_docs_content:
                return {
                    "status": "error",
                    "message": "No valid documents found"
                }

            # -------------------------
            # Extract structured case info
            # -------------------------
            extracted_case = self.extractor.extract(
                all_docs_content
            )

            # -------------------------
            # Load full laws.json
            # -------------------------
            laws_data = self._load_laws()

            # -------------------------
            # Generate final study
            # -------------------------
            prompt = build_study_prompt(
                extracted_case=extracted_case,
                laws=laws_data,
                documents=all_docs_content
            )

            final_study = self.llm.generate(prompt)

            return {
                "status": "success",
                "mode": "study",
                "study": final_study,
                "extracted_case": extracted_case,
                "laws_used": "full_laws_json"
            }

        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }

    # -------------------------
    # Load laws file
    # -------------------------
    def _load_laws(self):
        if not os.path.exists(self.laws_path):
            print("⚠️ laws.json not found")
            return {}

        with open(
            self.laws_path,
            "r",
            encoding="utf-8"
        ) as f:
            return json.load(f)