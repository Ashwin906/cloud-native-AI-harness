from harness.config import GROQ_API_KEY
from langchain_groq import ChatGroq

async def call_llm(model: str, messages: list[dict[str,str]]) -> str:
    llm = ChatGroq(model=model, temperature=0, max_retries=2, api_key=GROQ_API_KEY)
    response = await llm.ainvoke(messages)
    return str(response.content)