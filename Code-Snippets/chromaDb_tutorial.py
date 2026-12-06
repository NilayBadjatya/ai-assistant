import os
import chromadb
from chromadb.config import Settings
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv('BASE_URL'),
    api_key=os.getenv('API_KEY')
)

EMBED_MODEL = os.getenv('EMBEDDING_MODEL')

def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )

    return response.data[0].embedding

chunks = {
    "c0": "Leave Policy - Maternity Leave\nMaternity leave is 26 weeks of paid leave for the first two children.",
    "c1": "Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees.",
    "c2": "Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip. Approved claims are reimbursed within 7 working days.",
    "c3": "Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM.",
}

ids = list(chunks.keys())
documents = list(chunks.values())

embeddings = []
for s in documents:
    embedding = get_embedding(s)
    embeddings.append(embedding)

chroma = chromadb.Client(
    Settings(
        chroma_db_impl="duckdb+parquet",
        persist_directory="./chromadbStorage",
    )
)

zorvex_technology = chroma.get_or_create_collection(
    name = 'zorvex_technology'
)

zorvex_technology.upsert(
    ids = ids,
    documents = documents,
    embeddings = embeddings,
)

query = "When is the production deploymne allowed?"
query_embedding = get_embedding(query)

result = zorvex_technology.query(
    query_embeddings = [query_embedding],
    n_results = 1
)

print("Query: ", query)
print("Result: ", result)