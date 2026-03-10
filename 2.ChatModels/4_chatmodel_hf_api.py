from langchain_huggingface import HuggingFaceEndpoint

llm = HuggingFaceEndpoint(
    repo_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    task="text-generation",
    huggingfacehub_api_token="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",
    temperature=0.7,
    max_new_tokens=128,
)

response = llm.invoke("What is the capital of India?")
print(response)
