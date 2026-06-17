"""LCEL chains for the RAG conversation.

Two LLM steps:
    1. Contextualize: given chat history + a possible-elliptical follow-up 
       question, rewrite it into a standalone query. This is what gets fed to
       the hybrid retriever, so follow-ups like "What about its limitations?"
       resolve correctly.
    2. Answer: given the retrieved context (with source tags) + history +
       question, produce a grounded answer.

Retrieval itself is NOT wired into LCEL retriever object here because our 
hybrid pipeline needs a DB session. Instead chat_service calls
contextualize_question(), runs retrieval, then calls answer_question().
"""

from functools import lru_cache

from langchain_core.documents import Document
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

from app.core.config import get_settings

settings = get_settings()


@lru_cache
def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.openai_api_key,
        temperature=0
    )


# ---1. Contextualization chain ---

_CONTEXTUALIZE_SYSTEM = (
    "Given a chat history and the latest user question which might reference "
    "context in the chat history, formulate a standalone question which can be "
    "understood without the chat history. Do NOT answer the question, just "
    "reformulate it if needed and otherwise return it as is."
)

_contextualize_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", _CONTEXTUALIZE_SYSTEM),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}")
    ]
)


def contextualize_question(question: str, chat_history: list[BaseMessage]) -> str:
    """Rewrite a follow-up into a standalone question. No-op if no history."""
    if not chat_history:
        return question
    chain = _contextualize_prompt | get_llm() | StrOutputParser()
    return chain.invoke({"question": question, "chat_history": chat_history})


# --- 2. Answer chain ---

_ANSWER_SYSTEM = (
    "You are a study assitant answering questions about the user's uploaded "
    "documents. Use ONLY the provided context to answer. If the context does "
    "not contain the answer, say you don't have enough information in the "
    "provided documents.\n\n"
    "Each context block is tagged with a source like [filename p.N]. When you "
    "use information from a block, cite it inline using the exact tag.\n\n"
    "Context:\n{context}"
)

_answer_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", _ANSWER_SYSTEM),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}")
    ]
)


def _format_context(docs: list[Document]) -> str:
    blocks = []
    for d in docs:
        tag = f"[{d.metadata.get('filename', '?')} p.{d.metadata.get('page', '?')}]"
        blocks.append(f"{tag}\n{d.page_content}")
    return "\n\n---\n\n".join(blocks)


def answer_question(
    question: str, docs: list[Document], chat_history: list[BaseMessage]
) -> str:
    """Generate a grounded answer from retrieved docs."""
    chain = _answer_prompt | get_llm() | StrOutputParser()
    return chain.invoke(
        {
            "question": question,
            "context": _format_context(docs),
            "chat_history": chat_history
        }
    )


def to_messages(rows: list[tuple[str, str]]) -> list[BaseMessage]:
    """Convert (role, content) tuples from the DB into LangChain messages"""
    messages: list[BaseMessage] = []
    for role, content in rows:
        if role == "human":
            messages.append(HumanMessage(content=content))
        else:
            messages.append(AIMessage(content=content))
    return messages
