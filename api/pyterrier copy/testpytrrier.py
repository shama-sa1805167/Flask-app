import pyterrier as pt


if not pt.started():
    pt.init()

# small dataset of documents
docs = [
    {"docno": "1", "text": "Prayer is the second pillar of Islam."},
    {"docno": "2", "text": "Muslims must perform prayer five times a day."},
    {"docno": "3", "text": "Fasting during Ramadan is a great act of worship."},
    {"docno": "4", "text": "Zakat is the third pillar of Islam."},
    {"docno": "5", "text": "Hajj is the pilgrimage to Mecca."}
]

#index the documents
index_path = "./pyterrier_iindndex"  #store the index
indexer = pt.IterDictIndexer(index_path, overwrite=True)  #indexer
index_ref = indexer.index(docs)  # Index the documents

print("Indexing complete!")

#load the index
index = pt.IndexFactory.of(index_ref)

# create a BM25 retriever
bm25 = pt.BatchRetrieve(index, wmodel="BM25")

#search
query = "What is the second pillar of Islam?"
results = bm25.search(query)

# display the results
print("\n🔍 Search results for query:", query)
print(results[["docno", "score", "text"]])