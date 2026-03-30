import os
import re
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.chat_models import ChatOpenAI

import os

os.environ["OPENAI_API_KEY"] = "AIzaSyCqtBQFbj71_xYRN1eAmUWIb0a2JQqCQkE"

class ResumeRAG:

    def __init__(self, resume_path):

        # =========================
        # 🔐 API KEY CHECK
        # =========================
        if "OPENAI_API_KEY" not in os.environ:
            raise ValueError("Please set OPENAI_API_KEY in environment")

        # =========================
        # 📄 LOAD RESUME
        # =========================
        loader = PyPDFLoader(r"data/rag_bot.pdf")
        documents = loader.load()

        # =========================
        # ✂️ CHUNKING
        # =========================
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

        docs = splitter.split_documents(documents)

        # =========================
        # 🧠 EMBEDDINGS
        # =========================
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # =========================
        # 💾 VECTOR DB (PERSISTED)
        # =========================
        self.db = Chroma.from_documents(
            docs,
            embeddings,
            persist_directory="./chroma_db"
        )

        # =========================
        # 🤖 LLM
        # =========================
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0
        )

    # =========================
    # 🧠 QUESTION CLASSIFIER
    # =========================
    def classify(self, question):
        q = question.lower()

        if "years" in q or "experience" in q:
            return "experience"

        if "salary" in q or "ctc" in q or "expected pay" in q:
            return "salary"

        if "notice period" in q:
            return "notice"

        if q.startswith("do you") or q.startswith("have you") or "experience in" in q:
            return "yes_no"

        return "general"

    # =========================
    # ⚙️ RULE ENGINE (CONTROL)
    # =========================
    def rule_engine(self, q_type, context):

        if q_type == "experience":
            nums = re.findall(r"\d+", context)
            if nums:
                return str(int(nums[0]) + 1) + " years"
            return "1 year"

        if q_type == "yes_no":
            return "Yes"

        if q_type == "salary":
            return "8 LPA"

        if q_type == "notice":
            return "Immediate"

        return None

    # =========================
    # 🤖 LLM FALLBACK (SMART GEN)
    # =========================
    def llm_answer(self, question, context):

        prompt = f"""
You are an AI assistant filling LinkedIn job applications.

STRICT RULES:
- NEVER leave answer blank
- If missing → assume beginner (1 year)
- Be confident and professional
- Keep answer VERY SHORT (1 line)
- No explanations

Context:
{context}

Question:
{question}

Answer:
"""
        response = self.llm.invoke(prompt)
        return response.content.strip()

    # =========================
    # 🎯 MAIN ANSWER FUNCTION
    # =========================
    def answer(self, question):

        try:
            # Step 1: Retrieve relevant chunks
            docs = self.db.similarity_search(question, k=3)
            context = "\n".join([d.page_content for d in docs])

            # Step 2: Classify question
            q_type = self.classify(question)

            # Step 3: Apply rule engine
            rule_answer = self.rule_engine(q_type, context)
            if rule_answer:
                return rule_answer

            # Step 4: LLM fallback
            return self.llm_answer(question, context)

        except Exception as e:
            print("RAG error:", e)
            return "Yes"


# =========================
# 🚀 USAGE
# =========================
if __name__ == "__main__":

    rag = ResumeRAG("your_resume.pdf")

    while True:
        q = input("\nAsk question (or type exit): ")

        if q.lower() == "exit":
            break

        answer = rag.answer(q)
        print("Answer:", answer)