import pandas as pd
import os
import streamlit as st
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from utils.config import CSV_FILENAME

@st.cache_resource
def load_and_prep_data():
    if not os.path.exists(CSV_FILENAME):
        st.error(f"❌ File '{CSV_FILENAME}' not found.")
        st.stop()
        
    df = pd.read_csv(CSV_FILENAME)
    
    # 🧹 Clean Column Names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    rename_map = {'engine_capacity(cc)': 'engine_capacity', 'reg_year': 'registration_year'}
    df = df.rename(columns=rename_map)
    
    # 🛠️ Data Type Fixes
    df['registration_year_dt'] = pd.to_datetime(df['registration_year'], errors='coerce')
    df['reg_year_clean'] = df['registration_year_dt'].dt.year
    
    numeric_cols = ['price', 'km_driven', 'engine_capacity', 'overall_cost', 'make_year']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Create Searchable Features
    df['search_features'] = df['model'].astype(str) + " " + df['title'].astype(str)

    # RAG Content
    def make_desc(row):
        return (f"Car: {row.get('make_year', '')} {row.get('brand', '')} {row.get('model', '')}. "
                f"Price: {row.get('price', 'N/A')}. Transmission: {row.get('transmission', '')}. "
                f"Fuel: {row.get('fuel_type', '')}. KM Driven: {row.get('km_driven', '')}. "
                f"Ownership: {row.get('ownership', '')}. Engine Capacity: {row.get('engine_capacity', '')}. "
                f"Registration Year: {row.get('registration_year', '')}. Overall Cost: {row.get('overall_cost', '')}. "
                f"Has Insurance: {row.get('has_insurance', '')}. Spare Key: {row.get('spare_key', '')}. "
                f"Registration Number: {row.get('reg_number', '')}. Title: {row.get('title', '')}. "
                f"Features: {row.get('search_features', '')}")
    
    df['rag_content'] = df.apply(make_desc, axis=1)
    df = df.fillna("Unknown")
    return df

@st.cache_resource
def setup_vector_db(_df):
    DB_PATH = "faiss_car_index"  # Name of the folder to save data
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # Check if we already saved it before
    if os.path.exists(DB_PATH):
        print("Loading Vector DB from local folder...")
        vector_db = FAISS.load_local(DB_PATH, embeddings, allow_dangerous_deserialization=True)
    else:
        print("⚙️ Building Vector DB from scratch...")
        docs = [Document(page_content=row["rag_content"], metadata=row.to_dict()) for index, row in _df.iterrows()]
        vector_db = FAISS.from_documents(docs, embeddings)
        
        # SAVE IT TO DISK
        vector_db.save_local(DB_PATH)
        print("✅ Vector DB saved to disk!")
        
    return vector_db.as_retriever(search_kwargs={"k": 7})

# Global Accessors
try:
    df = load_and_prep_data()
    retriever = setup_vector_db(df)
except Exception as e:
    st.error(f"Critical Data Error: {e}")
    st.stop()