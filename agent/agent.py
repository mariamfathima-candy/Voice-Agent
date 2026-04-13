"""
LangChain-based Voice Agent with Context Engineering and RAG
Company: SpaceMarvel.ai
"""

from langchain_community.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from langchain.llms import OpenAI
from langchain.vectorstores import FAISS
from langchain.embeddings import OpenAIEmbeddings
from langchain.document_loaders import TextLoader

# Language mapping
LANGUAGE_MAP = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam"
}

# Load documents for RAG
loader = TextLoader(["docs/faq.txt", "docs/services.txt"])
documents = loader.load()

# Vector store
embeddings = OpenAIEmbeddings(
    openai_api_key="YOUR_OPENAI_API_KEY"
)
vectorstore = FAISS.from_documents(documents, embeddings)

# Memory (TEXT ONLY)

memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

# LLM
llm = OpenAI(openai_api_key="YOUR_OPENAI_API_KEY")

# RAG Chain
rag_chain = ConversationalRetrievalChain(
    llm=llm,
    retriever=vectorstore.as_retriever(),
    memory=memory
)

# Language-aware agent
def agent_respond(user_input: str, language: str = "en"):
    """
    Generate a response in the same language as the user.
    """
    language_name = LANGUAGE_MAP.get(language, "English")

    # Language instruction injected into the prompt
    system_instruction = (
        f"Always respond in {language_name}. "
        "Be natural, concise, and conversational."
    )

    # Combine instruction + user input
    prompt = f"{system_instruction}\nUser: {user_input}"

    response = rag_chain.run(prompt)
    return response
