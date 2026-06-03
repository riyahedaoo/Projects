import streamlit as st
from agent import main_agent
from rag_for_notes import vectorstore


st.set_page_config(page_title="Financial Advisor Agent", layout="wide")

st.title("📊 Financial Advisor Agent")
st.markdown("Ask me anything about your tickers, macro trends, or stock insights!")

user_query = st.text_input("Enter your query:", placeholder="e.g. Compare Zomato macro outlook with Book 1 theme")

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
relevant_docs = retriever.get_relevant_documents(user_query)

if st.button("Ask"):
    if user_query:
        with st.spinner("Thinking..."):
            response = main_agent.run(user_query)
        st.markdown("### ✅ Response")
        st.markdown(response.content)
    else:
        st.warning("Please enter a query first.")