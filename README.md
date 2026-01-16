# RAG Chatbat with Groq, Llama 3 & FAISS

Bu proje, **LangChain**, **Groq (Llama 3)** ve **FAISS** teknolojilerini kullanarak dokümanlarınızla (PDF) konuşmanızı sağlayan bir **RAG (Retrieval-Augmented Generation)** uygulamasıdır. 

Windows ortamında ve Python 3.12 ile sorunsuz çalışması için `ChromaDB` yerine daha hızlı ve hafif olan `FAISS` vektör veritabanı tercih edilmiştir.

## 🚀 Özellikler

- **Model:** Meta Llama 3 (8B) - Groq API üzerinden ultra hızlı yanıtlar.
- **Veritabanı:** FAISS (Facebook AI Similarity Search) - CPU üzerinde çalışan yüksek performanslı vektör arama motoru.
- **Embedding:** HuggingFace BGE (BAAI/bge-base-en) - Metinleri vektöre çevirmek için.
- **Doküman Desteği:** PDF dosyalarını yükleyip analiz edebilir.
- **Dil:** Türkçe prompt desteği ile Türkçe cevaplar verir.

## 📋 Gereksinimler

Projenin çalışması için aşağıdaki araçların yüklü olması gerekir:
- Python 3.10 veya üzeri (3.12 desteklenir)
- Groq API Anahtarı

## 🛠️ Kurulum

1. **Projeyi İndirin:**
   Proje dosyalarını bilgisayarınıza indirin veya kopyalayın.

2. **Gerekli Kütüphaneleri Yükleyin:**
   Terminali açın ve proje klasörüne gidip şu komutu çalıştırın:
   ```bash
   pip install -r requirements.txt
   ```
   *Not: `requirements.txt` dosyanızda `faiss-cpu`, `langchain-groq` ve `langchain-community` olduğundan emin olun.*

3. **.env Dosyasını Hazırlayın:**
   Proje ana dizininde `.env` adında bir dosya oluşturun ve içine Groq API anahtarınızı ekleyin:
   ```env
   GROQ_API_KEY=gsk_sizin_uzun_api_anahtariniz_buraya
   ```

##  ▶️ Kullanım

Bu proje bir Jupyter Notebook (`rag_chat.ipynb`) üzerinden çalıştırılmak üzere tasarlanmıştır.

1. **Notebook'u Açın:**
   VS Code veya Jupyter Lab ile `rag_chat.ipynb` dosyasını açın.

2. **PDF Dosyanızı Ekleyin:**
   Analiz etmek istediğiniz PDF dosyasını proje klasörüne koyun ve kod içindeki dosya adını güncelleyin:
   ```python
   loader = PDFPlumberLoader("DosyanizinAdi.pdf")
   ```

3. **Hücreleri Sırasıyla Çalıştırın:**
   Yukarıdan aşağıya doğru tüm kod bloklarını çalıştırın.
   - Kod, PDF'i okuyacak, parçalara bölecek ve FAISS veritabanına kaydedecektir.
   - Son adımda `rag_chain.invoke("Sorunuz buraya")` kısmına sorunuzu yazarak cevap alabilirsiniz.

## ❓ Sık Sorulan Sorular

**S: Neden ChromaDB yerine FAISS kullanılıyor?**
C: Windows üzerinde Python 3.12 kullanırken `chromadb` kurulumu C++ derleme araçları gerektirebilir ve hata verebilir. FAISS ise önceden derlenmiş paketler sunduğu için çok daha kolay kurulur ve daha hızlı çalışır.

**S: "IProgress not found" uyarısı nedir?**
C: Bu sadece görsel bir yükleme çubuğu uyarısıdır, kodun çalışmasını engellemez. `pip install ipywidgets` komutu ile çözülebilir.

## 🤝 Katkıda Bulunma
Herhangi bir hata bulursanız veya özellik eklemek isterseniz, lütfen bir "Issue" açın veya "Pull Request" gönderin.
