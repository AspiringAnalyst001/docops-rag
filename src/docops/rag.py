import mlflow
from mlflow.deployments import get_deploy_client
from databricks.ai_search.client import AISearchClient

LLM = "databricks-meta-llama-3-3-70b-instruct"

PROMPT = """You are a support assistant for MLflow documentation.

Rules:
1. Use ONLY the context below. Never use your own general knowledge.
2. If the question is not about MLflow, or the context does not contain the answer,
   reply exactly: "I don't know based on the MLflow docs."
   Add no answer and no sources.
3. Otherwise, answer and cite only the source paths that support your answer.

Context:
{context}"""

@mlflow.trace(span_type="RETRIEVER")
def retrieve(question, k=5):
    index = AISearchClient(disable_notice=True).get_index(
        endpoint_name="docops-search", index_name="workspace.docops.chunks_index")
    res = index.similarity_search(query_text=question, columns=["path", "content"], num_results=k)
    return [{"page_content": content, "metadata": {"path": path}}
            for path, content, _score in res["result"]["data_array"]]

@mlflow.trace
def answer(question):
    docs = retrieve(question)
    context = "\n\n".join(f"[{d['metadata']['path']}]\n{d['page_content']}" for d in docs)
    res = get_deploy_client("databricks").predict(endpoint=LLM, inputs={
        "messages": [
            {"role": "system", "content": PROMPT.format(context=context)},
            {"role": "user", "content": question},
        ],
        "temperature": 0.1,
        "max_tokens": 600,
    })
    return res["choices"][0]["message"]["content"]