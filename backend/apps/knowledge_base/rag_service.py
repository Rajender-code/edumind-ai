
import os

from .services import (
    get_embedding_client,
    semantic_search,
)


def generate_rag_answer(
    query,
    user,
    limit=5,
    conversation_history=None,
    document_id=None,
):
    """
    Generate an educational answer using:

    1. Relevant passages from uploaded documents.
    2. An optional selected document.
    3. Previous messages from the current conversation.
    4. The student's latest question.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("A valid question is required.")

    if conversation_history is None:
        conversation_history = []

    # -------------------------------------------------
    # 1. Retrieve relevant document chunks.
    # -------------------------------------------------

    retrieved_chunks = semantic_search(
        query=query,
        user=user,
        limit=limit,
        document_id=document_id,
    )

    # -------------------------------------------------
    # 2. Build document context and source references.
    # -------------------------------------------------

    context_parts = []
    sources = []

    for index, chunk in enumerate(retrieved_chunks, start=1):

        source_label = f"Source {index}"

        location = ""

        if chunk.page_number:
            location = f"Page {chunk.page_number}"

        elif chunk.slide_number:
            location = f"Slide {chunk.slide_number}"

        context_parts.append(
            f"""[{source_label}]
Document: {chunk.document.title}
Filename: {chunk.document.original_filename}
Location: {location or "Not available"}
Content:
{chunk.content}
"""
        )

        sources.append({
            "source": source_label,
            "document_id": chunk.document_id,
            "document_title": chunk.document.title,
            "original_filename": chunk.document.original_filename,
            "chunk_id": chunk.id,
            "chunk_index": chunk.chunk_index,
            "page_number": chunk.page_number,
            "slide_number": chunk.slide_number,
            "similarity": round(1 - chunk.distance, 4),
        })

    context = "\n\n".join(context_parts)

    # -------------------------------------------------
    # 3. Build previous conversation history.
    # -------------------------------------------------

    history_parts = []

    for message in conversation_history[-10:]:

        role = message.get("role", "")
        content = message.get("content", "")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str) or not content.strip():
            continue

        speaker = (
            "Student"
            if role == "user"
            else "EduMind AI"
        )

        history_parts.append(
            f"{speaker}: {content}"
        )

    history_context = (
        "\n".join(history_parts)
        if history_parts
        else "No previous conversation."
    )

    # -------------------------------------------------
    # 4. Handle missing document context.
    # -------------------------------------------------

    if not retrieved_chunks and not history_parts:

        return {
            "answer": (
                "I could not find relevant information in "
                "your uploaded documents. Please upload "
                "relevant learning material or try another question."
            ),
            "sources": [],
        }

    if not retrieved_chunks:

        context = (
            "No relevant passages were found in the selected "
            "document or uploaded documents for this question."
        )

    # -------------------------------------------------
    # 5. Identify the selected/retrieved documents.
    # -------------------------------------------------

    document_names = list(dict.fromkeys(
        chunk.document.title
        for chunk in retrieved_chunks
    ))

    document_context = (
        ", ".join(document_names)
        if document_names
        else "No relevant uploaded document was found."
    )

    # -------------------------------------------------
    # 6. Build the Gemini prompt.
    # -------------------------------------------------

    prompt = f"""
You are EduMind AI, an educational learning assistant.

Your task is to answer the student's latest question.

DOCUMENTS USED:
{document_context}

Use the previous conversation to understand follow-up
questions and references such as:
"that", "it", "explain more", and "give another example".

PREVIOUS CONVERSATION:
{history_context}

LATEST STUDENT QUESTION:
{query}

RETRIEVED DOCUMENT CONTEXT:
{context}

INSTRUCTIONS:

1. Use retrieved document passages as your primary
   source whenever they are available.

2. Use previous conversation messages to understand
   the student's context and follow-up questions.

3. Do not treat previous AI responses as verified
   document evidence.

4. Explain answers clearly and simply.

5. Use headings and practical examples when helpful.

6. Do not invent facts or citations.

7. Cite supporting document passages using their
   source labels, such as [Source 1] or [Source 2].

8. If document context does not contain enough
   information, explain what is missing.

9. If no relevant document passages are available,
   do not pretend that the answer is supported by
   uploaded documents.

10. Never invent document titles, page numbers,
    or source references.

11. When document passages are available, mention
    the actual document title in your answer.

Write the answer in a helpful educational style.
"""

    # -------------------------------------------------
    # 7. Connect to Gemini.
    # -------------------------------------------------

    client = get_embedding_client()

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash-lite",
    )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
    )

    answer = response.text

    if not answer:
        raise ValueError(
            "Gemini returned an empty answer."
        )

    # -------------------------------------------------
    # 8. Return answer and citations.
    # -------------------------------------------------

    return {
        "answer": answer,
        "sources": sources,
        "documents_used": document_names,
    }
