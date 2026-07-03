import streamlit as st
import os
import json
from pdf_processor import process_pdf
from query_router import route_query
from context_builder import build_context
from llama_pipeline import generate_teaching_guide

st.set_page_config(page_title="Teacher Learning Guide", page_icon="📚")
st.title("📚 Teacher Learning Guide")
st.write("Upload a textbook PDF and ask questions to generate a teaching guide!")

uploaded_file = st.file_uploader("Upload your textbook PDF", type=["pdf"])

if uploaded_file:
    os.makedirs("documents", exist_ok=True)
    pdf_path = f"documents/{uploaded_file.name}"

    with open(pdf_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.success(f"PDF uploaded: {uploaded_file.name} ✅")

    # Temporary debug section — shows raw PDF text to check chapter format
    with st.expander("🔍 Debug: View Raw PDF Text"):
        from llama_index.core import SimpleDirectoryReader
        debug_docs = SimpleDirectoryReader(input_files=[pdf_path]).load_data()
        debug_text = "\n".join([d.text for d in debug_docs])

        idx = debug_text.find("Chapter")
        if idx == -1:
            idx = debug_text.lower().find("unit")
        if idx == -1:
            idx = 0

        st.write(f"Found keyword at index: {idx}")
        st.text_area("PDF text around chapters", debug_text[idx:idx+3000], height=400)
        st.text_area("First 2000 characters (start of PDF)", debug_text[:2000], height=300)

    if "tree" not in st.session_state:
        with st.spinner("Building RAPTOR tree... this may take a few minutes ⏳"):
            index_path, tree = process_pdf(pdf_path)
            st.session_state.tree = tree
        st.success("RAPTOR tree built successfully! ✅")

    query = st.text_input("Ask a question about the textbook:")

    if st.button("Generate Teaching Guide"):
        if query:
            with st.spinner("Searching textbook and web... ⏳"):
                retrieved = route_query(query, st.session_state.tree)
                context = build_context(retrieved)

            chapter_name = retrieved["textbook"].get("chapter_name", "")
            if chapter_name:
                st.info(f"📖 Retrieved from: **{chapter_name}**")

            with st.spinner("Generating teaching guide... ⏳"):
                guide = generate_teaching_guide(query, context)

            st.markdown("## 📖 Teacher Learning Guide")
            st.markdown(guide)

            with st.expander("📄 View Textbook Source"):
                st.write(retrieved["textbook"]["content"])

            with st.expander("🌐 View Web Sources"):
                st.write(retrieved["web"]["content"])
        else:
            st.warning("Please enter a question!")