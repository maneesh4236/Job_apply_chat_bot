from langchain_community.vectorstores import Chroma

def multi_query(question):
    return [
        question,
        f"Explain {question}",
        f"Skills related to {question}",
        f"Experience related to {question}"
    ]

def retrieve_docs(db, question):
    queries = multi_query(question)
    all_docs = []

    for q in queries:
        docs = db.similarity_search(q, k=8)
        all_docs.extend(docs)

    # remove duplicates
    unique_docs = list({d.page_content: d for d in all_docs}.values())
    return unique_docs