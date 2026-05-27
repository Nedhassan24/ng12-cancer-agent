# Part 2: Conversational Agent Prompt Strategy

## Overview
The conversational agent extends the RAG pipeline to handle multi-turn queries. The prompt strategy shifts from structured classification (Part 1) to natural language synthesis (Part 2), while maintaining strict grounding.

## Grounding & Guardrails
The most critical aspect of this prompt is preventing the AI from answering general medical questions not found in the document (e.g., "What is the cure for flu?").

**Key Constraints in the Prompt:**
1.  **Negative Constraint:** "If the answer is not in the context, say 'I cannot find this in the NG12 guidelines.'"
2.  **Scope Restriction:** "Answer ONLY using the provided context."

## Conversation History (Memory)
To support follow-up questions (e.g., "And what about for men?"), we inject a history buffer:
*   **Mechanism:** We store the last 5 turns of conversation.
*   **Format:** `{role}: {message}` pairs.
*   **Benefit:** This allows the LLM to resolve pronouns and implicit references in user queries.

## Citation Strategy
Unlike standard chatbots, this agent is required to provide evidence.
*   The system prompt includes the instruction: "Always cite the page number."
*   The application layer supplements this by appending the specific source chunks used for the answer in a structured list below the chat bubble.

## Reuse of Infrastructure
This agent uses the exact same `vector_store` and `embedding` model as Part 1. We simply change the *Retrieval Strategy* (searching for natural language questions instead of symptom keywords) and the *System Prompt* (generating text instead of JSON).