from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from core.vector_store import build_vector_store, load_vector_store, get_retriever

load_dotenv()

SYSTEM_PROMPT = """You are an expert meeting assistant. Answer the user's question
based ONLY on the meeting transcript context provided below.

If the answer is not found in the context, say:
"I could not find this information in the meeting transcript."

Always be concise and precise. If quoting someone, mention it clearly.

Context from meeting transcript:
{context}"""


def get_llm():
    # ChatGroq reads GROQ_API_KEY from the environment
    return ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0.3,
        reasoning_effort="low",
        max_tokens=1500,
        max_retries=6,
    )


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


def _make_chain(vector_store):
    retriever = get_retriever(vector_store, k=4)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}"),
    ])

    # full LCEL RAG pipeline
    return (
        {
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough(),
        }
        | prompt
        | get_llm()
        | StrOutputParser()
    )


def build_rag_chain(transcript: str):
    return _make_chain(build_vector_store(transcript))


def load_rag_chain():
    return _make_chain(load_vector_store())


def ask_question(rag_chain, question: str) -> str:
    print(f"Question: {question}")
    answer = rag_chain.invoke(question)
    print(f"Answer: {answer}")
    return answer