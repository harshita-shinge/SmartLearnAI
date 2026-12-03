
import streamlit as st
from pypdf import PdfReader

# Page Configuration
st.set_page_config(
    page_title="SmartLearnAI",
    page_icon="📚",
    layout="wide"
)

# Application Title
st.title("📚 SmartLearnAI")
st.subheader("Your Personal AI Study Assistant")

st.write("Upload your PDF notes to get started.")

# Initialize Chat History
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# PDF Upload
uploaded_file = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)

if uploaded_file is not None:

    try:
        # Extract PDF Text
        pdf_reader = PdfReader(uploaded_file)
        extracted_text = ""

        for page in pdf_reader.pages:
            extracted_text += page.extract_text() or ""

        if not extracted_text.strip():

            st.warning(
                "No readable text found in this PDF. "
                "Please upload a text-based PDF."
            )

        else:

            st.success("PDF uploaded successfully!")

            # Display Extracted Text
            with st.expander("View Extracted PDF Text"):
                st.text_area(
                    "Your PDF Content",
                    extracted_text,
                    height=300
                )

            st.divider()

            # Notes Summary
            st.header("📝 Notes Summary")

            if st.button("Generate Summary"):

                sentences = extracted_text.replace(
                    "\n", " "
                ).split(".")

                sentences = [
                    sentence.strip()
                    for sentence in sentences
                    if sentence.strip()
                ]

                summary = ". ".join(sentences[:5])

                st.success("Summary generated successfully!")
                st.write(summary)

            st.divider()

            # AI Chatbot
            st.header("🤖 Ask Questions from Your Notes")

            with st.form("chat_form", clear_on_submit=True):

                question = st.text_input(
                    "Enter your question about the PDF"
                )

                ask_button = st.form_submit_button("Ask AI")

            if ask_button:

                if question.strip():

                    words = [
                        word.lower().strip(".,?!")
                        for word in question.split()
                        if len(word) > 2
                    ]

                    sentences = [
                        sentence.strip()
                        for sentence in extracted_text.replace(
                            "\n", " "
                        ).split(".")
                        if sentence.strip()
                    ]

                    matching_sentences = []

                    for sentence in sentences:

                        score = sum(
                            1
                            for word in words
                            if word in sentence.lower()
                        )

                        if score > 0:
                            matching_sentences.append(
                                (score, sentence)
                            )

                    matching_sentences.sort(
                        key=lambda item: item[0],
                        reverse=True
                    )

                    if matching_sentences:

                        answer = " ".join(
                            sentence
                            for score, sentence
                            in matching_sentences[:3]
                        )

                    else:

                        answer = (
                            "Answer not found in your PDF notes."
                        )

                    st.session_state.chat_history.append({
                        "question": question,
                        "answer": answer
                    })

                else:

                    st.warning("Please enter your question.")

            # Chat History
            st.subheader("💬 Chat History")

            for chat in st.session_state.chat_history:

                st.markdown("**You:** " + chat["question"])

                st.markdown(
                    "**SmartLearnAI:** " + chat["answer"]
                )

                st.divider()

            # Clear Chat History
            if st.button("Clear Chat History"):

                st.session_state.chat_history = []
                st.rerun()

    except Exception as e:

        st.error("Unable to process this PDF.")
        st.exception(e)

