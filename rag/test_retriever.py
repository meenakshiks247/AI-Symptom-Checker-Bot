from rag_service import retrieve_by_query

question = input("Enter question: ")

docs = retrieve_by_query(question)

print("\nRetrieved Document\n")

print(docs[0])