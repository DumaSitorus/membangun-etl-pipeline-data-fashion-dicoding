from utils.extract import scrape_product
from utils.transform import transform_to_DataFrame, transform_data
from utils.load import store_to_csv, store_to_postgre, store_to_spreadsheet

def main():
    """
    Fungsi utama untuk proses end-to-end data produk fashion Dicoding.

    Langkah-langkah:
    1. Scraping data produk dari website menggunakan scrape_product.
    2. Mengubah data mentah menjadi pandas DataFrame.
    3. Transformasi data meliputi konversi harga ke Rupiah, filter data invalid, parsing rating, dll.
    4. Menyimpan data ke PostgreSQL, CSV, dan Google Spreadsheet.

    Output:
    - File CSV lokal: 'products.csv'
    - Database PostgreSQL: tabel 'producttoscrape'
    - Google Spreadsheet: range 'Sheet1!A2' pada spreadsheet_id yang ditentukan
    """
    BASE_URL = 'https://fashion-studio.dicoding.dev/page{}.html'

    all_products_data = scrape_product(BASE_URL)
    
    if all_products_data:
        # Mengubah data menjadi DataFrame
        DataFrame = transform_to_DataFrame(all_products_data)
        print(DataFrame)
        DataFrame.to_csv("data_scrape.csv", index=False)

        # Mentransformasikan data (misalnya konversi mata uang, rating, dll)
        DataFrame = transform_data(DataFrame, 16000)   # Mentransformasikan data
        
        # Menyimpan data ke PostgreSQL
        db_url = 'postgresql+psycopg2://developer:supersecretpassword@localhost:5432/productsdb'
        store_to_postgre(DataFrame, db_url)  

        # Menyimpan data ke CSV
        store_to_csv(DataFrame, "products.csv")

        # Menyimpan data ke Google Spreadsheet
        spreadsheet_id = '1ZxJUYdn-tRjGKFkxIldounCswdm2ymZt4En4fuYnqd4'  
        range_name = 'Sheet1!A2'  
        store_to_spreadsheet(DataFrame, spreadsheet_id, range_name)

    else:
        print("Tidak ada data yang ditemukan.")
 
if __name__ == '__main__':
    main()