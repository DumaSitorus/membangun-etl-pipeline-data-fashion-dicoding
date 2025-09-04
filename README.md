# Membangun ETL Pipeline Data Fashion Dicoding
**Proyek Akhir: Membangun ETL Pipeline Sederhana**


## Deskripsi Proyek  
ETL Pipeline Data Fashion Dicoding adalah proyek yang bertujuan untuk mengambil dan mempersiapkan data-data kompetitor perusahaan fashion agar bisa siap pakai oleh tim data science. Jadi, fokus utama proyek ini adalah membuat ETL pipeline sederhana untuk mengambil, mempersiapkan, dan menyimpan data-data kompetitor. Data yang diambil melalui laman website akan dibersihkan dan disimpan kedalam dokumen CSV, database PostgreSQL, dan Google Sheets.

## Sumber Data
[Laman Website Fashion Dicoding](https://fashion-studio.dicoding.dev)

## Pernyataan Masalah
Petumbuhan perdagangan dalam bidang fashion dan design meningkat pesat. Hal ini menyebabkan banyak sekali kompetitor yang mahir mahir memainkan Harga, promo, hingga model baju baru. Menanggapi kejadian tersebut perusahaan perlu untuk melakukan penelitian terhadap harga produk kompetitor yang relevan yaitu Fashion Studio yang kerap merilis berbagai produk fashion, seperti kaos oblong (t-shirt), celana (pants), jaket (jacket), hingga pakaian luar (outerwear).

## Struktur Proyek 
📁 submission-pemda/ </ br>
├── 📁 tests</ br>
│   ├── test_extract.py</ br>
│   ├── test_transform.py</ br>
│   └── test_load.py</ br>
├── 📁 utils</ br>
│   ├── extract.py</ br>
│   ├── transform.py</ br>
│   ├── load.py</ br>
├── 📁 result-evident</ br>
├── main.py</ br>
├── requirements.txt</ br>
├── submission.txt</ br>
├── products.csv</ br>
├── data_scrape.csv</ br>
├── .coverage</ br>

## Persyaratan awal
- Python 3.6 atau lebih
- Database PostgreSQL server
- Google API credentials (google-sheets-api.json)

## Cara Menjalankan  
1. Clone repository:  
   ```bash
   git clone https://github.com/DumaSitorus/membangun-etl-pipeline-data-fashion-dicoding.git
   cd submission-pemda
   pip install -r requirements.txt
   ```
2. Creating virtual environment:
    ```bash
   python -m venv .env
   .env\Scripts\activate.bat 
   ```
3. Install dependency: 
    ```bash
   pip install -r requirements.txt
   ```
4. Running ETL Pipeline:
    ```bash
   python main.py
   ```
   
5. Running Testing:
    ```bash
   python -m pytest tests
   ```
   
6. Test coverage report:
    ```bash
   coverage run -m pytest tests
    coverage report
   ```
