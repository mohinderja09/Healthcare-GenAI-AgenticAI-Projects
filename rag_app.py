from pathlib import Path
import chromadb
import ollama

# Load the document
text = Path("claims.txt").read_text(encoding="utf-8")

# Split the document into chunks
chunk_size = 300
chunks = [
    text[i:i + chunk_size]
    for i in range(0, len(text), chunk_size)
]

# Create a persistent ChromaDB database
client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="healthcare_claims"
)

# Convert each chunk into embeddings
for index, chunk in enumerate(chunks):
    result = ollama.embed(
        model="embeddinggemma",
        input=chunk
    )

    collection.upsert(
        ids=[f"chunk_{index}"],
        documents=[chunk],
        embeddings=[result["embeddings"][0]]
    )

print("Healthcare document indexed successfully!")

# Ask questions repeatedly
while True:
    question = input("\nAsk a question (or type exit): ").strip()

    if question.lower() == "exit":
        print("RAG application closed.")
        break

    if not question:
        print("Please enter a question.")
        continue

    # Convert the question into an embedding
    query_result = ollama.embed(
        model="embeddinggemma",
        input=question
    )

    # Search for relevant document chunks
    results = collection.query(
        query_embeddings=[query_result["embeddings"][0]],
        n_results=min(3, len(chunks))
    )

    retrieved_chunks = results["documents"][0]
    context = "\n\n".join(retrieved_chunks)

    # Generate a response using retrieved context
    answer = ollama.chat(
        model="llama3.2",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a healthcare claims assistant. "
                    "Answer only using the provided context. "
                    "If the information is missing, say "
                    "'I don't know based on the document.'"
                )
            },
            {
                "role": "user",
                "content": (
                    f"Context:\n{context}\n\n"
                    f"Question: {question}"
                )
            }
        ]
    )

    print("\nRetrieved Context:")
    print(context)

    print("\nRAG Answer:")
    print(answer["message"]["content"])