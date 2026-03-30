import os
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from rag.classifier import classify_question
from rag.retriever import retrieve_docs
from rag.reranker import rerank
from rag.reasoning import analyze_and_answer
from rag.rules import rule_engine
from rag.utils import build_context

load_dotenv()

class ResumeRAG:

    def __init__(self, pdf_path):

        loader = PyPDFLoader(pdf_path)
        docs = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=400,
            chunk_overlap=50
        )

        docs = splitter.split_documents(docs)

        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.db = Chroma.from_documents(docs, embeddings)

    def answer(self, question):

        # 1. classify
        q_type = classify_question(question)

        # 2. retrieve
        docs = retrieve_docs(self.db, question)

        # 3. rerank
        docs = rerank(question, docs)

        # 4. context
        context = build_context(docs)

        # 5. rule engine
        rule_ans = rule_engine(q_type, question, context)
        if rule_ans:
            return rule_ans

        # 6. reasoning LLM
        result = analyze_and_answer(question, context)

        # extract final answer
        if "Final Answer:" in result:
            return result.split("Final Answer:")[-1].strip()

        return result