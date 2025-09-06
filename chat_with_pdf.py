import streamlit as st
import os
import tempfile
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader, PyMuPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langgraph.graph import state

# Load environment variables
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "conversation" not in st.session_state:
    st.session_state.conversation = None
if "vector_store_path" not in st.session_state:
    st.session_state.vector_store_path = None
if "processed_files" not in st.session_state:
    st.session_state.processed_files = set()
if "clear_input" not in st.session_state:
    st.session_state.clear_input = False

# Streamlit app title
st.title("Multi-PDF Chat AI Agent")
st.write("Tải lên các file PDF và đặt câu hỏi về nội dung!")

# Advanced settings
with st.expander("Cài đặt nâng cao"):
    chunk_size = st.slider("Kích thước đoạn văn bản", 500, 2000, 1000, 100)
    chunk_overlap = st.slider("Độ chồng lấn đoạn văn bản", 0, 500, 200, 50)

# File uploader for multiple PDFs
uploaded_files = st.file_uploader("Tải lên file PDF", type=["pdf"], accept_multiple_files=True)


# Function to process PDFs and create/update vector store
def process_pdfs(uploaded_files, chunk_size=1000, chunk_overlap=200, existing_vector_store=None):
    documents = []
    temp_dir = tempfile.gettempdir()

    for uploaded_file in uploaded_files:
        try:
            # Generate unique temporary file name
            temp_file = os.path.join(temp_dir, f"{uploaded_file.name}_{os.urandom(8).hex()}.pdf")
            with open(temp_file, "wb") as f:
                f.write(uploaded_file.getbuffer())

            # Load and process PDF
            loader = PyMuPDFLoader(temp_file)
            docs = loader.load()
            if not docs:
                st.warning(f"Không thể trích xuất nội dung từ {uploaded_file.name}")
                continue
            documents.extend(docs)

            # Clean up temporary file
            os.remove(temp_file)
        except Exception as e:
            st.error(f"Lỗi khi xử lý {uploaded_file.name}: {str(e)}")
            continue

    if not documents:
        st.error("Không có tài liệu nào được xử lý thành công.")
        return existing_vector_store, None

    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = text_splitter.split_documents(documents)

    # Create or update vector store
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        if existing_vector_store:
            # Add new documents to existing vector store
            existing_vector_store.add_documents(chunks)
            vector_store = existing_vector_store
        else:
            # Create new vector store
            vector_store = FAISS.from_documents(chunks, embeddings)

        # Save vector store to disk
        vector_store_path = os.path.join(temp_dir, "faiss_index")
        vector_store.save_local(vector_store_path)
        return vector_store, vector_store_path
    except Exception as e:
        st.error(f"Lỗi khi tạo/cập nhật vector store: {str(e)}")
        return None, None


# Process PDFs when uploaded
if uploaded_files:
    # Filter new files only
    new_files = [f for f in uploaded_files if f.name not in st.session_state.processed_files]
    if new_files:
        with st.spinner("Đang xử lý PDF..."):
            result = process_pdfs(new_files, chunk_size, chunk_overlap, st.session_state.vector_store)
            if result:
                st.session_state.vector_store, st.session_state.vector_store_path = result
                # Update processed files
                st.session_state.processed_files.update(f.name for f in new_files)
                try:
                    # Initialize or update conversation chain
                    llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)
                    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
                    st.session_state.conversation = ConversationalRetrievalChain.from_llm(
                        llm=llm,
                        retriever=st.session_state.vector_store.as_retriever(),
                        memory=memory
                    )
                    st.success(f"Đã xử lý {len(new_files)} file PDF mới thành công!")
                except Exception as e:
                    st.error(f"Lỗi khi khởi tạo LLM: {str(e)}")
                    st.session_state.vector_store = None
                    st.session_state.vector_store_path = None
                    st.session_state.processed_files.clear()
            else:
                st.error("Không thể xử lý các file PDF.")

# Chat interface
st.subheader("Đặt câu hỏi về nội dung PDF")
user_question = st.text_input("Câu hỏi của bạn:", placeholder="Nhập câu hỏi...", value="" if st.session_state.clear_input else st)

if user_question and st.session_state.conversation:
    with st.spinner("Đang tạo câu trả lời..."):
        try:
            response = st.session_state.conversation({"question": user_question})
            answer = response["answer"]
            st.session_state.chat_history.append(("You", user_question))
            st.session_state.chat_history.append(("AI", answer))
        except Exception as e:
            st.error(f"Lỗi khi tạo câu trả lời: {str(e)}")

# Display chat history with pagination
if st.session_state.chat_history:
    st.subheader("Lịch sử trò chuyện")
    for role, message in st.session_state.chat_history:
        if role == "You":
            st.write(f"**Bạn**: {message}")
        else:
            st.write(f"**AI**: {message}")

# Reset button with confirmation
if st.button("Xóa lịch sử và dữ liệu"):
    st.session_state.chat_history = []
    st.session_state.clear_input = True # Clear input field using session state key
    st.session_state.pop("chat_page", None)
    st.success("Đã xóa lịch sử và dữ liệu thành công!")
    st.rerun()
