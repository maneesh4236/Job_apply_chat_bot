from langchain_community.chat_models import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def analyze_and_answer(question, context):
    prompt = f"""
You are an AI job assistant.

Steps:
1. Understand question type
2. Extract relevant info
3. Avoid wrong numbers (ignore phone, dates)
4. If skill not found → say No
5. Keep answer SHORT

Context:
{context}

Question:
{question}

Return:
Reasoning:
Final Answer:
"""

    response = llm.invoke(prompt)
    return response.content