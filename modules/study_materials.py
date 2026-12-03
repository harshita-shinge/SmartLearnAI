
import streamlit as st

from modules.pdf_processor import (
    extract_pdf_text,
    create_chunks
)

from modules.ai_service import summarize_notes

from modules.tutor import (
    ask_from_pdf,
    ask_general_tutor
)


def render_study_materials():

    st.title("📚 AI Study Assistant")

    st.write(
        "Upload your study notes and learn "
        "with your personal AI tutor."
    )

    uploaded_file = st.file_uploader(
        "Upload your PDF notes",
        type=["pdf"]
    )

    if uploaded_file is not None:

        try:
            # Avoid processing the same file repeatedly
            file_key = (
                uploaded_file.name,
                len(uploaded_file.getvalue())
            )

            if st.session_state.get("pdf_key") != file_key:

                pages = extract_pdf_text(uploaded_file)

                chunks = create_chunks(pages)

                st.session_state["pdf_pages"] = pages
                st.session_state["pdf_chunks"] = chunks
                st.session_state["pdf_key"] = file_key

                st.success("PDF processed successfully!")

            pages = st.session_state["pdf_pages"]
            chunks = st.session_state["pdf_chunks"]

            st.info(
                f"Pages extracted: {len(pages)} | "
                f"Text chunks: {len(chunks)}"
            )

            tab1, tab2 = st.tabs([
                "📝 Summarize Notes",
                "💬 Ask AI Tutor"
            ])

            with tab1:

                if st.button("Generate Summary"):

                    full_text = "\n".join(
                        page["text"] for page in pages
                    )

                    with st.spinner("Generating summary..."):

                        try:
                            summary = summarize_notes(
                                full_text
                            )

                            st.session_state[
                                "pdf_summary"
                            ] = summary

                        except Exception as error:
                            st.error(str(error))

                if "pdf_summary" in st.session_state:
                    st.markdown(
                        st.session_state["pdf_summary"]
                    )

            with tab2:

                question = st.text_input(
                    "Ask a question about your PDF"
                )

                if st.button("Ask AI"):

                    if question.strip():

                        with st.spinner(
                            "Finding relevant information..."
                        ):

                            try:
                                answer = ask_from_pdf(
                                    question,
                                    chunks
                                )

                                st.markdown("### AI Answer")
                                st.write(answer)

                            except Exception as error:
                                st.error(str(error))

                    else:
                        st.warning("Enter a question first.")

        except Exception as error:
            st.error(f"PDF processing failed: {error}")


def render_general_tutor():

    st.title("🤖 AI Personal Tutor")

    question = st.text_area(
        "Enter the topic or question you want explained"
    )

    if st.button("Explain Topic"):

        if question.strip():

            with st.spinner("AI tutor is thinking..."):

                try:
                    answer = ask_general_tutor(question)

                    st.markdown("### Explanation")
                    st.write(answer)

                except Exception as error:
                    st.error(str(error))

        else:
            st.warning("Please enter a topic.")
