import streamlit as st
import os
from rag_chat import get_rag_chain, create_vector_db, add_pdf_to_db
from langchain_core.messages import HumanMessage, AIMessage

# Sayfa Ayarları
st.set_page_config(page_title="TDG Chatbot", page_icon="🤖")

# Sohbet Geçmişini Başlat (EN BAŞTA OLMALI)
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Ana Sayfa Logosu (Google tarzi ortalanmis)
col1, col2, col3 = st.columns([1, 6, 1])

st.image("https://tdg-global.net/wp-content/uploads/2018/07/TDG-Logo-Long3.png", use_container_width=True)

st.title("🤖 TDG Chatbot")
st.caption("🚀 TDG Global ve ilgili web siteleri hakkında sorularınızı yanıtlayan yapay zeka asistanı.")

# Yan menü (Sidebar)
from config import TARGET_URLS

# ... (Imports)

with st.sidebar:
    # Logo Ekleme (Otomatik Çekme) - User düzeltmişti
    st.image("https://tdg-global.net/wp-content/uploads/2018/07/TDG-Logo-Long3.png", width=350)
    
    st.header("Ayarlar")
    
    # PDF Yükleme Alanı
    st.subheader("📄 PDF Yükle")
    uploaded_file = st.file_uploader("Bir PDF dosyası sürükleyin", type="pdf")
    
    if uploaded_file is not None:
        if st.button("PDF'i Veritabanına Ekle"):
            with st.spinner("PDF işleniyor..."):
                success = add_pdf_to_db(uploaded_file)
                if success:
                    st.success("PDF başarıyla eklendi!")
                else:
                    st.error("PDF eklenirken hata oluştu.")
    
    st.divider()

    if st.button("Veritabanını Yenile (Web Scraping)"):
        with st.spinner("Siteler taranıyor ve veritabanı güncelleniyor..."):
            create_vector_db()
        st.success("Veritabanı başarıyla güncellendi!")
    
    st.markdown("---")
    st.divider()

    st.subheader("🌐 Taranan Kaynaklar")
    for url in TARGET_URLS:
        st.markdown(f"- [{url}]({url})")
        
    st.markdown("---")
    
    # Sohbeti İndir Butonu
    if len(st.session_state.chat_history) > 0:
        chat_str = "TDG Chatbot - Sohbet Geçmişi\n" + "="*30 + "\n\n"
        for msg in st.session_state.chat_history:
            role = "Kullanıcı" if isinstance(msg, HumanMessage) else "Asistan"
            chat_str += f"{role}: {msg.content}\n{'-'*20}\n"
            
        st.download_button(
            label="📩 Sohbeti İndir (TXT)",
            data=chat_str,
            file_name="sohbet_gecmisi.txt",
            mime="text/plain"
        )
    
    st.markdown("---")
    st.caption("👨‍💻 Geliştirici: **Serdar YARDIMCI**")
    st.caption("© 2026 Tüm Hakları Saklıdır.")



# RAG Zincirini Yükle (Cache kullanarak tek seferde yükler)
@st.cache_resource
def load_chain():
    return get_rag_chain()

try:
    chain = load_chain()
except Exception as e:
    st.error(f"Sistem yüklenirken hata oluştu: {e}")
    st.stop()

# Geçmiş mesajları ekrana çiz
for message in st.session_state.chat_history:
    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.markdown(message.content)
    elif isinstance(message, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(message.content)

# Kullanıcıdan veri girişi
if prompt := st.chat_input("Sorunuzu buraya yazın..."):
    # Kullanıcı mesajını göster
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Cevabı üretirken bekleme simgesi
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        with st.spinner("Düşünüyor..."):
            try:
                # Zinciri çalıştır
                # Dikkat: Geçmişi (chat_history) listesini de gönderiyoruz
                response = chain.invoke({
                    "input": prompt,
                    "chat_history": st.session_state.chat_history
                })
                answer = response["answer"]
                sources = response.get("context", [])
                
                # Cevabı göster
                message_placeholder.markdown(answer)
                
                # Kaynakları göster (Expander içinde)
                with st.expander("📚 Referans Kaynaklar (Kanıt)"):
                    for i, doc in enumerate(sources):
                        source_name = doc.metadata.get("source", "Bilinmeyen Kaynak")
                        content_snippet = doc.page_content[:300] + "..."
                        st.markdown(f"**Kaynak {i+1}:** [{source_name}]({source_name})")
                        st.caption(f"_{content_snippet}_")
                        st.divider()

                # Hafızaya kaydet
                st.session_state.chat_history.append(HumanMessage(content=prompt))
                st.session_state.chat_history.append(AIMessage(content=answer))
                
            except Exception as e:
                message_placeholder.error(f"Hata: {e}")
