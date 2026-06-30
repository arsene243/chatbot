import os
import truststore
truststore.inject_into_ssl()

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_classic.chains import RetrievalQA
from langchain_classic.prompts import PromptTemplate

app = FastAPI()

# 1. Chargement du document DIT
loader = PyPDFLoader("Licence-Big-Data-DIT.pdf")
documents = loader.load()
text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
texts = text_splitter.split_documents(documents)

# 2. Embeddings locaux (Évite l'erreur 429)
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vectorstore = FAISS.from_documents(texts, embeddings)

# 3. Prompt personnalisé pour l'examen
template = """Tu es l'assistant IA du Dakar Institute of Technology (DIT). 
Utilise les extraits suivants pour répondre à la question. 
Si tu ne connais pas la réponse, dis simplement que tu ne sais pas, n'invente rien.

Contexte: {context}
Question: {question}
Réponse en français:"""

QA_PROMPT = PromptTemplate(template=template, input_variables=["context", "question"])

# 4. Configuration du LLM (Correction de l'erreur 404)
# On utilise 'gemini-1.5-flash' sans préfixe ou avec selon la version
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2
)

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever(),
    chain_type_kwargs={"prompt": QA_PROMPT}
)

class Query(BaseModel):
    message: str

@app.post("/chat")
async def chat(query: Query):
    try:
        response = qa_chain.invoke({"query": query.message})
        return {"response": response["result"]}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)