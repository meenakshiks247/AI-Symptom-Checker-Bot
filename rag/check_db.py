import chromadb

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_collection("medical_knowledge")

print("Total Documents:", collection.count())

result = collection.get(limit=3)

for doc in result["documents"]:
    print("\n---------------------------")
    print(doc)