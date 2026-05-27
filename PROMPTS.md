# Part 1: Risk Assessor Prompt Strategy

## Overview
The goal of the Risk Assessor agent is to deterministically evaluate a patient's symptoms against the NICE NG12 guidelines. The strategy prioritizes accuracy and structured output over conversational fluency.

## The System Prompt Logic
The prompt is constructed using a **Chain-of-Thought (CoT)** approach with strict data grounding.

### 1. Role Definition
*   **Persona:** "Expert Clinical Decision Support Agent."
*   **Constraint:** The agent is explicitly told it is restricted to the provided context.

### 2. Context Injection
We inject two distinct blocks of information:
*   `{patient_data}`: The JSON object containing age, gender, symptoms, and history.
*   `{context}`: The retrieved chunks from the Vector Database (RAG).

### 3. Step-by-Step Reasoning Instructions
To prevent "hallucinations" (inventing medical rules), we force the model to follow a logical path:
1.  **Analyze Symptoms:** Identify key clinical features in the patient data.
2.  **Cross-Reference:** Look for those specific keywords in the provided NG12 text.
3.  **Classify:** Determine if the condition matches "Urgent Referral," "Urgent Investigation," or "Routine."
4.  **Cite:** Extract the page number found in the vector chunk metadata.

### 4. Output Formatting
The prompt explicitly demands a **JSON** response. This is critical for the application layer (`app/main.py`) to parse the result programmatically and display it neatly in the UI.

## Temperature Setting
We use `temperature=0`. This ensures that if the same patient is processed twice, the result is identical every time (deterministic behavior), which is a requirement for clinical software.