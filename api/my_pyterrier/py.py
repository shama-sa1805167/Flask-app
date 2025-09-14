import pyterrier as pt

# if not pt.started():
#     pt.init()


documents = [
    {'docno': '1', 'text': 'This is a sample document for indexing.'},
    {'docno': '2', 'text': 'This document will also be indexed.'},
    {'docno': '3', 'text': 'Another example of a document.'}
]


index_dir = "E:/bacil/project25/my_pyterrier/ar"
indexer = pt.IterDictIndexer(index_dir)
index_ref = indexer.index(documents)


print(f"Index created at: {index_dir}")

retriever = pt.BatchRetrieve(index_ref, wmodel="BM25")


query = "sample document"

results = retriever.search(query)

print(results)
