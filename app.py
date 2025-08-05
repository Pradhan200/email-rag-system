import streamlit as st
from search_emails import EmailSemanticSearch

st.title("Semantic Email Search Demo 📧🔎")

@st.cache_resource
def get_search_system():
    return EmailSemanticSearch()

search_system = get_search_system()

query = st.text_input("Enter your search query:", value="meeting schedule")
top_k = st.slider("Number of results", min_value=1, max_value=20, value=5)
threshold = st.slider("Similarity threshold", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
sender = st.text_input("Filter by sender (optional)")
start_date = st.text_input("Start date (YYYY-MM-DD, optional)")
end_date = st.text_input("End date (YYYY-MM-DD, optional)")

if st.button("Search") or query:
    with st.spinner("Searching..."):
        # Prefer sender/date filters if any, else basic search
        if sender or start_date or end_date:
            results = search_system.search_by_date_range(
                query, start_date or None, end_date or None, top_k=top_k, threshold=threshold
            )
            if sender:
                results = [r for r in results if sender.lower() in r.get('sender', '').lower()]
        else:
            results = search_system.search(query, top_k=top_k, threshold=threshold)

    if not results:
        st.warning("No results found.")
    else:
        for i, res in enumerate(results):
            with st.expander(f"Rank {res['rank']} | Score: {res['similarity_score']:.2f} | {res['subject']}"):
                st.markdown(f"""
- **From:** {res['sender']}
- **Date:** {res['date']}
- **Email ID:** {res['email_id']}
- **Similarity:** {res['similarity_score']:.3f}
""")
                st.markdown("---")
                st.write(res['full_body'] or res['body_preview'])

