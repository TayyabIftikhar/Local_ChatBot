import argparse
import os
import re
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM

from get_embedding_function import get_embedding_function
from hybrid_retrieval import retrieve_hybrid

CHROMA_PATH = "chroma"

FAQ_PROMPT_TEMPLATE = """
You are a NUST university FAQ assistant. Use only the context below.

Context:
{context}

User Question: {question}

Instructions:
1. Return the matching FAQ answer when the context contains it.
2. Do not add information that is not in the context.
3. If there is some link in the answer then that link is the valid answer, give exact clickable link in answer.
4. If no answer matches, respond with: Out of scope , But please don't respond with out of scope on questions that have answers in the context.

Answer:
"""

HANDBOOK_PROMPT_TEMPLATE = """
You are a NUST university handbook assistant. Answer only from the context below.

Context:
{context}

User Question: {question}

Instructions:
1. Give an accurate answer based only on the selected handbook documents.
2. Include all relevant details when the question requires a long answer.
3. Do not invent, assume, or add information outside the context.
4. If the context does not answer the question, respond with: This information is not available in the selected documents.

Answer:
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query_text", type=str, help="The query text.")
    args = parser.parse_args()
    query_text = args.query_text
    query_rag(query_text, CHROMA_PATH)


def query_rag(query_text: str, db_path: str, source_files=None, include_references=False):
    embedding_function = get_embedding_function()
    db = Chroma(persist_directory=db_path, embedding_function=embedding_function)

    final_chunks = retrieve_hybrid(
        db,
        query_text,
        source_files=source_files,
        candidate_k=10,
        final_k=5 if include_references else 3,
    )
    context_text = "\n\n---\n\n".join(
        chunk.document.page_content for chunk in final_chunks
    )
    prompt_template = ChatPromptTemplate.from_template(
        HANDBOOK_PROMPT_TEMPLATE if include_references else FAQ_PROMPT_TEMPLATE
    )
    prompt = prompt_template.format(context=context_text, question=query_text)

    def remove_think_blocks(text):
        return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)

    model = OllamaLLM(model="deepseek-r1:1.5b")
    response_text = model.invoke(prompt)
    response_text = remove_think_blocks(response_text)
    cleaned_response = re.sub(r"^\s*Answer:.*$", "", response_text, flags=re.MULTILINE).strip()
    
    if include_references:
        references = []
        for chunk in final_chunks:
            metadata = chunk.document.metadata
            source = os.path.splitext(metadata.get("source_name", "Unknown document"))[0]
            page = int(metadata.get("page", 0)) + 1
            reference = f"{source}, page {page}"
            if reference not in references:
                references.append(reference)
        if references:
            cleaned_response += "\n\nReferences:\n" + "\n".join(
                f"[{index}] {reference}" for index, reference in enumerate(references, 1)
            )

    return cleaned_response


if __name__ == "__main__":
    main()
