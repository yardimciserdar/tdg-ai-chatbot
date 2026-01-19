# 🤖 TDG Chatbot (Web & PDF RAG)

**TDG Global** ve ilgili web siteleri hakkında sorularınızı yanıtlayan, gelişmiş bir yapay zeka asistanı. 
Bu proje **RAG (Retrieval-Augmented Generation)** teknolojisini kullanarak hem web sitelerindeki güncel bilgileri hem de yüklenen PDF belgelerini analiz eder ve Llama-3 modeli ile cevaplar.

---

## 🚀 Özellikler

*   **🌐 Hibrit Veri Kaynağı:** Hem web sitelerini (Web Scraping) hem de PDF dosyalarını tarar.
*   **🧠 Akıllı Hafıza:** Sohbet geçmişini hatırlar (Context-Aware).
*   **🌍 Çoklu Dil Desteği:** Türkçe sorursanız Türkçe, İngilizce sorursanız İngilizce cevap verir.
*   **🔍 Kaynak Gösterme:** Cevapların dayanağı olan kaynakları (URL ve Metin Alıntısı) gösterir.
*   **🎨 Modern Arayüz:** Streamlit ile geliştirilmiş kullanıcı dostu web arayüzü.
*   **📂 Raporlama:** Sohbet geçmişini `.txt` olarak indirme imkanı.

---

## 🛠️ Kurulum

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyin.

### 1. Gereksinimler
*   Python 3.8 veya üzeri
*   Groq API Anahtarı (Ücretsiz alınabilir)

### 2. Kurulum Adımları

```bash
# 1. Projeyi klonlayın (veya indirin)
git clone https://github.com/KULLANICI_ADINIZ/PROJE_ADINIZ.git
cd PROJE_ADINIZ

# 2. Sanal Ortam Oluşturun (Önerilen)
python -m venv myenv
# Windows için:
myenv\Scripts\activate
# Mac/Linux için:
# source myenv/bin/activate

# 3. Kütüphaneleri Yükleyin
pip install -r requirements.txt
```

### 3. Ayarlar
Proje ana dizininde `.env` adında bir dosya oluşturun ve API anahtarınızı ekleyin:

```properties
GROQ_API_KEY="gsk_..."
USER_AGENT="MyRAGChatbot/1.0"
```

İstediğiniz Web Sitelerini `config.py` dosyasından düzenleyebilirsiniz:
```python
TARGET_URLS = [
    "https://tdg-global.net/",
    "https://baska-bir-site.com"
]
```

---

## ▶️ Çalıştırma

Uygulamayı başlatmak için terminale şu komutu yazın:

```bash
streamlit run app.py
```

Tarayıcınızda otomatik olarak `http://localhost:8501` adresinde açılacaktır.

---

## 🧩 Proje Yapısı

*   `app.py`: Streamlit arayüz kodu (Frontend).
*   `rag_chat.py`: RAG motoru, veritabanı ve LLM işlemleri (Backend).
*   `config.py`: Ayarlar ve URL listesi.
*   `requirements.txt`: Gerekli kütüphane listesi.
*   `web_db/`: Vektör veritabanı (Otomatik oluşur).

---

## 👨‍💻 Geliştirici

**Serdar YARDIMCI**  
© 2026 Tüm Hakları Saklıdır.
