
from retriever import retrieve_documents
from llm import load_llm


def generate_answer(question, user_id=None, chat_history=None):

    # 1. Retrieve relevant company + personal documents
    documents = retrieve_documents(
        question,
        user_id=user_id,
        top_k=5
    )

    # 2. Prepare context and source details
    context_parts = []
    sources = []

    for i, doc in enumerate(documents or []):

        source_name = doc.metadata.get(
            "source", "Unknown"
        )

        page_number = doc.metadata.get(
            "page", "Unknown"
        )

        if isinstance(page_number, int):
            page_number += 1

        context_parts.append(
            f"[Source {i + 1}]\n{doc.page_content}"
        )

        source_item = {
            "source": source_name,
            "page": page_number
        }

        if source_item not in sources:
            sources.append(source_item)

    context = "\n\n".join(context_parts)

    # 3. Load LLM
    llm = load_llm()

    # 4. Prepare previous conversation context
    history_text = ""

    if chat_history:
        if isinstance(chat_history, list):
            history_text = "\n".join(
                str(item) for item in chat_history[-6:]
            )
        else:
            history_text = str(chat_history)

    # 5. Grounded + general knowledge prompt
    prompt = f"""
You are an intelligent Enterprise IT Knowledge Assistant.

Your job is to answer employee questions clearly and accurately.

DOCUMENT CONTEXT:
{context if context else "No relevant documents were retrieved."}

PREVIOUS CONVERSATION:
{history_text if history_text else "No previous conversation available."}

CURRENT EMPLOYEE QUESTION:
{question}

IMPORTANT ANSWERING RULES:

1. First understand the employee's current question.
2. Use previous conversation to understand follow-up questions.
3. If the employee asks for a specific number of points,
   provide exactly that many numbered points.
4. If the employee says "give me like 10 points",
   understand the topic from the previous conversation.
5. If relevant information is available in documents,
   prioritize that information.
6. Do not include unrelated document information.
7. If documents do not contain enough information,
   use your general knowledge to answer accurately.
8. When using general knowledge, clearly mention:
   "Note: Additional explanation is based on general knowledge,
   not specifically available in the uploaded documents."
9. Never invent company-specific policies, employee details,
   or facts that are not supported by documents.
10. Use simple, clear English.
11. Use numbered lists for point-based questions.
12. Include source references such as [Source 1] only
    when the information is supported by that source.
13. For simple questions, answer briefly.
14. For detailed questions, provide a useful explanation.
15. Do not say information is unavailable if the question
    can be answered using general knowledge.

ANSWER:
"""

    # 6. Generate answer
    response = llm.invoke(prompt)

    answer = response.content.strip()

    # 7. Return answer and sources
    return {
        "answer": answer,
        "sources": sources
    }


# Test
if __name__ == "__main__":

    result = generate_answer(
        "How can I create a secure password?",
        user_id=1
    )

    print("\nANSWER:\n")
    print(result["answer"])

    print("\nSOURCES:\n")

    for source in result["sources"]:
        print(source)
