import mlflow
import os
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
    index =     index = search_client().get_index(
        endpoint_name="docops-search", index_name="workspace.docops.chunks_index")
    res = index.similarity_search(query_text=question, columns=["path", "content"], num_results=k)
    return [{"page_content": content, "metadata": {"path": path}}
            for path, content, _score in res["result"]["data_array"]]

REFUSAL = "I don't know based on the MLflow docs."

GUARD = """You screen questions for an MLflow documentation assistant.
Reply YES if the question could be about MLflow or ML engineering
(tracking, models, tracing, evaluation, deployment), even if MLflow is not named.
Otherwise reply NO. Reply with one word only."""

def llm(system, user, max_tokens=600):
    res = get_deploy_client("databricks").predict(endpoint=LLM, inputs={
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0.0,
        "max_tokens": max_tokens,
    })
    return res["choices"][0]["message"]["content"]

@mlflow.trace
def answer(question):
    docs = retrieve(question)
    if llm(GUARD, question, max_tokens=5).strip().upper().startswith("NO"):
        return REFUSAL
    context = "\n\n".join(f"[{d['metadata']['path']}]\n{d['page_content']}" for d in docs)
    return llm(PROMPT.format(context=context), question)

def search_client():
    if not os.getenv("DATABRICKS_CLIENT_ID"):
        return AISearchClient(disable_notice=True)  # in a notebook
    host = os.environ["DATABRICKS_HOST"].removeprefix("https://")
    return AISearchClient(
        workspace_url=f"https://{host}",
        service_principal_client_id=os.environ["DATABRICKS_CLIENT_ID"],
        service_principal_client_secret=os.environ["DATABRICKS_CLIENT_SECRET"],
        disable_notice=True,
    )