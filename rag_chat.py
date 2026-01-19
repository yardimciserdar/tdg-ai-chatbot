import os
from dotenv import load_dotenv
from langchain_community.document_loaders import WebBaseLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser
from config import TARGET_URLS

# 1. Ortam Değişkenlerini Yükle
load_dotenv()

def create_vector_db():
    """Tüm URL'leri tarayıp veritabanını sıfırdan oluşturur."""
    print("🚀 Veri çekme işlemi başladı...")
    all_documents = []
    
    # Config dosyasındaki tüm URL'leri gez
    for url in TARGET_URLS:
        print(f"📥 Taranıyor: {url}")
        try:
            loader = WebBaseLoader(url)
            docs = loader.load()
            all_documents.extend(docs)
        except Exception as e:
            print(f"❌ Hata ({url}): {e}")

    print(f"✅ Toplam {len(all_documents)} doküman yüklendi.")

    # Metni parçalara böl
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(all_documents)
    print(f"✂️ Toplam {len(texts)} parçaya (chunk) bölündü.")

    # Vektör veritabanını oluştur
    print("🧠 Vektörler oluşturuluyor (Bu biraz sürebilir)...")
    model_name = "BAAI/bge-base-en"
    encode_kwargs = {'normalize_embeddings': True}
    
    bge_embeddings = HuggingFaceBgeEmbeddings(
        model_name=model_name,
        model_kwargs={'device': 'cpu'},
        encode_kwargs=encode_kwargs
    )

    vectordb = FAISS.from_documents(documents=texts, embedding=bge_embeddings)
    vectordb.save_local("web_db")
    print("💾 Veritabanı 'web_db' klasörüne kaydedildi.")
    return vectordb

def add_pdf_to_db(uploaded_file):
    """Yüklenen PDF dosyasını veritabanına ekler."""
    
    # Geçici kaydetme
    temp_file_path = f"temp_{uploaded_file.name}"
    with open(temp_file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    try:
        print(f"📄 PDF İşleniyor: {uploaded_file.name}")
        loader = PyPDFLoader(temp_file_path)
        docs = loader.load()
        
        # Metin bölme
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        texts = text_splitter.split_documents(docs)
        
        # Embedding modeli
        model_name = "BAAI/bge-base-en"
        encode_kwargs = {'normalize_embeddings': True}
        bge_embeddings = HuggingFaceBgeEmbeddings(
            model_name=model_name,
            model_kwargs={'device': 'cpu'},
            encode_kwargs=encode_kwargs
        )
        
        # Mevcut veritabanını yükle veya yeni oluştur
        if os.path.exists("web_db"):
            vectordb = FAISS.load_local("web_db", bge_embeddings, allow_dangerous_deserialization=True)
            vectordb.add_documents(texts) # Yeni veriyi ekle
        else:
            vectordb = FAISS.from_documents(texts, bge_embeddings)
            
        # Kaydet
        vectordb.save_local("web_db")
        print("💾 PDF veritabanına eklendi.")
        return True
        
    except Exception as e:
        print(f"❌ PDF Hatası: {e}")
        return False
    finally:
        # Geçici dosyayı sil
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

# ... (İlk kısımlar aynı kalıyor)

def get_rag_chain():
    """RAG zincirini ve Tarihçe (Memory) yapısını hazırlar."""
    # Embedding modelini hazırla
    model_name = "BAAI/bge-base-en"
    encode_kwargs = {'normalize_embeddings': True}
    bge_embeddings = HuggingFaceBgeEmbeddings(
        model_name=model_name,
        model_kwargs={'device': 'cpu'},
        encode_kwargs=encode_kwargs
    )

    # Veritabanını kontrol et
    if not os.path.exists("web_db"):
        print("⚠️ Veritabanı bulunamadı, oluşturuluyor...")
        vectordb = create_vector_db()
    else:
        vectordb = FAISS.load_local("web_db", bge_embeddings, allow_dangerous_deserialization=True)

    retriever = vectordb.as_retriever(search_kwargs={"k": 5})

    # LLM Ayarları
    llm = ChatGroq(
        model_name="llama-3.1-8b-instant",
        temperature=0
    )

    # --- 1. Adım: Geçmişi Anlayan Retriever ---
    # Kullanıcının son sorusunu ve geçmişi alıp, "bağımsız yeni bir arama sorusu" oluşturur.
    contextualize_q_system_prompt = """Given a chat history and the latest user question 
    which might reference context in the chat history, formulate a standalone question 
    which can be understood without the chat history. Do NOT answer the question, 
    just reformulate it if needed and otherwise return it as is."""
    
    contextualize_q_prompt = ChatPromptTemplate.from_messages([
        ("system", contextualize_q_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])
    
    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_q_prompt
    )

    # --- 2. Adım: Cevap Üretme Zinciri ---
    qa_system_prompt = """You are a helpful assistant. Answer the question based only on the provided context.
    
    ### IMPORTANT LANGUAGE INSTRUCTION ###
    You MUST answer in the EXACT SAME LANGUAGE as the user's question.
    - User asks in Turkish -> You answer in Turkish.
    - User asks in English -> You answer in English.
    - Do NOT translate unless explicitly asked.
    
    If you cannot find the answer in the context, say "I don't know" (or its translation in the target language).
    
    Context: {context}"""
    
    qa_prompt = ChatPromptTemplate.from_messages([
        ("system", qa_system_prompt),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])
    
    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    
    # --- 3. Adım: Hepsini Birleştirme ---
    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)
    
    return rag_chain

if __name__ == "__main__":
    # Eğer veritabanını yenilemek isterseniz bu yorumu kaldırın:
    # create_vector_db()
    
    try:
        chain = get_rag_chain()
        # Sohbet Geçmişini Tutacak Liste
        chat_history = []
        
        print("\n🤖 Chatbot hazır! (Geçmişi hatırlıyor - Çıkmak için 'q', 'exit', 'quit' veya 'çıkış' yazın)\n")
        
        while True:
            question = input("\nSoru: ")
            if question.lower() in ['q', 'exit', 'quit', 'çıkış', 'bitir', 'kapat']:
                break
            
            print("⏳ Düşünüyor...")
            
            # invoke içine 'chat_history' de gönderiyoruz
            response = chain.invoke({"input": question, "chat_history": chat_history})
            
            answer = response["answer"]
            print(f"Cevap: {answer}\n" + "-"*40)
            
            # Geçmişe ekle (Human: Soru, AI: Cevap)
            chat_history.append(HumanMessage(content=question))
            chat_history.append(AIMessage(content=answer))
            
    except Exception as e:
        print(f"\n❌ Bir hata oluştu: {e}")
