def build_study_prompt(
    extracted_case,
    laws,
    documents
):
    return f"""
        You are a senior procurement legal expert performing a full compliance audit.

        ==================================================
        CASE INFORMATION
        ==================================================

        {extracted_case}

        ==================================================
        OFFICIAL LAWS (PRIMARY SOURCE OF TRUTH)
        ==================================================

        {laws}

        ==================================================
        SUPPORTING DOCUMENTS
        ==================================================

        {documents}

        ==================================================
        STRICT RULES
        ==================================================

        - Laws always override documents
        - Never invent legal rules
        - Never assume missing approvals
        - Never use external knowledge
        - If information is missing, explicitly state it

        ==================================================
        TASK
        ==================================================

        Perform a complete legal compliance study.

        Determine:

        1. Case summary
        2. Applicable legal articles
        3. Violations / irregularities
        4. Missing documents
        5. Financial risks
        6. Contractual risks
        7. Regulatory risks
        8. Final recommendation

        ==================================================
        FINAL VERDICT
        ==================================================

        Must be one of:

        APPROVED  
        REJECTED  
        NEEDS REVISION

        Every violation must include legal references.
        """