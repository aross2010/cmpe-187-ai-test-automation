from collections import defaultdict

docs = {
    1: "Apple banana apple",
    2: "Banana orange",
    3: "apple Orange"
}

inverted_index = defaultdict(set)

for doc_id, text in docs.items():
    words = text.lower().split()
    for word in words:
        inverted_index[word].add(doc_id)

result = {word: sorted(list(doc_ids)) for word, doc_ids in inverted_index.items()}

print(result)