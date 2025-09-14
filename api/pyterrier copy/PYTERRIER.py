import os
import ssl
import pyterrier as pt
import pandas as pd
from googletrans import Translator

# Fix SSL certificate issues
ssl._create_default_https_context = ssl._create_unverified_context

# Initialize PyTerrier with proper Java settings
if not pt.started():
    pt.init(boot_packages=["com.github.terrierteam:terrier-prf:-SNAPSHOT"])

class IslamicSearchEngine:
    def __init__(self, index_dir="index"):
        self.index_dir = index_dir
        self.index = None
        self.documents = None
        self.translator = Translator()
        
        # Ensure index directory exists with absolute path
        self.index_dir = os.path.abspath(index_dir)
        os.makedirs(self.index_dir, exist_ok=True)

    def create_index(self, documents):
        # Store documents for later retrieval
        self.documents = documents
        
        # Create a pandas DataFrame from the documents
        df = pd.DataFrame(documents)
        
        # Create an indexer using IterDictIndexer
        indexer = pt.IterDictIndexer(self.index_dir, overwrite=True)
        # Configure for Arabic text
        indexer.setProperty("termpipelines", "")  # Disable stemming
        indexer.setProperty("tokeniser", "UTFTokeniser")  # Use UTF tokenizer
        
        # Index the documents
        indexref = indexer.index(df.to_dict('records'))
        self.index = pt.IndexFactory.of(indexref)
        
        print(f"Created index with {self.index.getCollectionStatistics().getNumberOfDocuments()} documents")

    def detect_language(self, text):
        """Detect if text contains Arabic characters"""
        arabic_range = range(0x0600, 0x06FF)
        return any(ord(char) in arabic_range for char in text)

    def translate_query(self, query):
        """Translate query to Arabic if it's in English"""
        if not self.detect_language(query):
            try:
                translation = self.translator.translate(query, dest='ar')
                return translation.text
            except Exception as e:
                print(f"Translation error: {e}")
                return query
        return query

    def search(self, query, num_results=5):
        if not self.index:
            raise Exception("Index not created yet")
        
        # Translate query if needed
        arabic_query = self.translate_query(query)
        print(f"\nSearching for: {arabic_query}")
            
        # Create a BM25 retrieval pipeline
        bm25 = pt.BatchRetrieve(self.index, wmodel="BM25", verbose=False)
        
        try:
            # Perform the search
            results = bm25.search(arabic_query)
            
            # Get the full documents with text
            if not results.empty:
                results = results.merge(pd.DataFrame(self.documents), on="docno")
            
            return results.head(num_results)
        except Exception as e:
            print(f"Search error: {e}")
            return pd.DataFrame()  # Return empty results on error

def main():
    # Create search engine instance
    search_engine = IslamicSearchEngine()

    try:
        # Load the QA data
        qa_data = pd.read_csv("scarp/bayenat/data_baynet.csv", encoding='utf-8')
        
        # Prepare documents for indexing
        documents = []
        for _, row in qa_data.iterrows():
            doc = {
                "docno": str(row["docno"]),
                "text": f"{row['question']} {row['answer']}",  # Combine Q&A for better search
                "question": row["question"],
                "answer": row["answer"]
            }
            documents.append(doc)
        
        # Create index
        search_engine.create_index(documents)
        
        # Interactive search loop
        print("\nIslamic Q&A Search Engine")
        print("Enter your questions in English or Arabic")
        print("Type 'exit' to quit\n")
        
        while True:
            query = input("\nEnter your question: ").strip()
            if query.lower() == 'exit':
                break
                
            results = search_engine.search(query)
            
            if not results.empty:
                print("\nSearch results:")
                for _, result in results.iterrows():
                    print(f"\nScore: {result['score']:.3f}")
                    print(f"Question: {result['question']}")
                    print(f"Answer: {result['answer']}")
                    print("-" * 80)
            else:
                print("\nNo results found. Try rephrasing your question.")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
