from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

load_dotenv()


def get_llm():
    # ChatGroq reads GROQ_API_KEY from the environment
    return ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0.2,
        reasoning_effort="low",
        max_tokens=1500,
        max_retries=6,
    )


def build_chain(system_prompt: str):
    llm = get_llm()
    return (
        RunnablePassthrough() | RunnableLambda(lambda x: {"text": x}) | ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{text}"),
        ]) | llm | StrOutputParser()
    )


def run_on_transcript(system_prompt: str, transcript: str) -> str:
    splitter = RecursiveCharacterTextSplitter(chunk_size=8000, chunk_overlap=200)
    chunks = splitter.split_text(transcript)
    chain = build_chain(system_prompt)

    results = [chain.invoke(chunk) for chunk in chunks]
    if len(results) == 1:
        return results[0]

    merge_chain = build_chain(
        "Merge these partial lists into one numbered list. Remove duplicates "
        "and 'none found' lines, unless nothing was found at all. "
        "Keep all details."
    )
    return merge_chain.invoke("\n\n".join(results))


def extract_action_items(transcript: str) -> str:
    return run_on_transcript(
        "You are an expert meeting analyst. From the meeting transcript, "
        "extract all action items. For each provide:\n"
        "- Task description\n"
        "- Owner (who is responsible)\n"
        "- Deadline (if mentioned, else write 'Not specified')\n\n"
        "Format as a numbered list. If none found say 'No action items found.'",
        transcript,
    )


def extract_key_decisions(transcript: str) -> str:
    return run_on_transcript(
        "You are an expert meeting analyst. From the meeting transcript, "
        "extract all key decisions made. Format as a numbered list. "
        "If none found say 'No key decisions found.'",
        transcript,
    )


def extract_questions(transcript: str) -> str:
    return run_on_transcript(
        "From the meeting transcript, extract all unresolved questions "
        "or topics needing follow-up. Format as a numbered list. "
        "If none found say 'No open questions found.'",
        transcript,
    )