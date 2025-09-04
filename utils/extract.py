import time
import datetime
import requests
from bs4 import BeautifulSoup
 
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
    )
}
 
def fetching_content(url):
    """Mengambil konten HTML dari URL yang diberikan.

    Args:
        url (str): URL web yang akan diambil kontennya.

    Returns:
        bytes | None: Konten HTML dalam bentuk bytes jika berhasil, 
        atau None jika terjadi kesalahan.

    Raises:
        requests.exceptions.RequestException: Jika permintaan ke URL gagal.
    """
    session = requests.Session()
    response = session.get(url, headers=HEADERS)
    try:
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as e:
        print(f"Terjadi kesalahan ketika melakukan requests terhadap {url}: {e}")
        return None
 
 
def extract_product_data(element):
    """ Mengambil data produk dari elemen HTML. 
    Mengekstrak informasi produk berupa judul, harga, rating, warna , ukuran, 
    gender dan menambahkan timestamp saat data diambil. JIka terjadi kesalahan, 
    fungsi mengembalikan nilai 'N/A'

    Args:
        element (bs4.element.Tag): Elemen HTML yang merepresentasikan
            sebuah produk (misalnya <article>).

    Returns:
        dict: Dictionary dengan struktur sebagai berikut:
            {
                "Title" (str): Judul produk atau 'N/A' jika tidak ditemukan.
                "Price" (str): Harga produk atau 'N/A' jika tidak ditemukan.
                "Rating" (str): Rating produk (misalnya "Rating: 4/5") atau 'N/A'.
                "Colors" (str): Warna produk atau 'N/A'.
                "Size" (str): Ukuran produk atau 'N/A'.
                "Gender" (str): Kategori gender produk atau 'N/A'.
                "Timestamp" (datetime.datetime): Waktu data diambil.
                "Error" (str, optional): Pesan error jika terjadi exception.
            }

    Raises:
        Exception: Kesalahan internal saat parsing elemen HTML.
        (Namun tidak menghentikan program karena tetap ditangani di dalam fungsi).
    """
    try:
        product_title = element.select_one('.product-title').text.strip() if element.select_one('.product-title') else 'N/A'
        product_price = element.select_one('.price').text.strip() if element.select_one('.price') else 'N/A'
    
        info_dict = {
            'Rating': 'N/A',
            'Colors': 'N/A',
            'Size': 'N/A',
            'Gender': 'N/A'
        }

        for p in element.find_all('p'):
            text = p.text.strip()
            if text.startswith('Rating'):
                info_dict['Rating'] = text
            elif 'Color' in text:
                info_dict['Colors'] = text
            elif 'Size' in text:
                info_dict['Size'] = text
            elif 'Gender' in text:
                info_dict['Gender'] = text
    
        timestamp = datetime.datetime.now()

        products = {
            "Title": product_title,
            "Price": product_price,
            "Rating": info_dict['Rating'],
            "Colors": info_dict['Colors'],
            "Size": info_dict['Size'],
            "Gender": info_dict['Gender'],
            "Timestamp": timestamp
        }

        return products
    
    except Exception as e:
        return {
            "Title": 'N/A',
            "Price": 'N/A',
            "Rating": 'N/A',
            "Colors": 'N/A',
            "Size": 'N/A',
            "Gender": 'N/A',
            "Timestamp": datetime.datetime.now(),
            "Error": str(e)
        }

 
def scrape_product(base_url, start_page=1, delay=2):
    """Scraping data produk dari situs web fashion Dicoding.
    Fungsi ini melakukan proses scraping secara bertahap dari halaman awal 
    hingga akhir dengan memastikan keberadaan tombol "next". Data produk yang 
    diambil mencakup judul, harga, rating, warna, ukuran, gender, serta timestamp. 
    Semua data dikembalikan dalam bentuk list of dict.

    Args:
        base_url (str): URL dasar yang digunakan untuk format pagination.
        start_page (int, optional): Nomor halaman awal untuk scraping.
        delay (int, optional): Jeda waktu (dalam detik) antar request untuk menghindari beban server
    Returns:
        list[dict]: List berisi data produk.

    Raises:
        requests.exceptions.ConnectionError: Jika koneksi ke server gagal.
        TimeoutError: Jika request melebihi batas waktu.
        Exception: Kesalahan lain saat proses scraping.
    """
    data = []
    page_number = start_page
 
    while True:
        try:
            if page_number ==1:
                url = 'https://fashion-studio.dicoding.dev/'

            else:
                url = base_url.format(page_number)

            print(f"Scraping halaman: {url}")
            content = fetching_content(url)
            if not content:
                break

            soup = BeautifulSoup(content, "html.parser")
            products_element = soup.find_all(class_='collection-card')

            # Extract semua product
            for element in products_element:
                product = extract_product_data(element)
                data.append(product)

            # Cek apakah ada tombol next
            next_button = soup.find('li', class_='page-item next')
            if next_button:
                page_number += 1
                time.sleep(delay)
            else:
                break
        
        except requests.exceptions.ConnectionError:
            print("Koneksi gagal")
            break

        except TimeoutError:
            print("Request timeout")
            break

        except Exception as e:
            print(f"Error saat scraping halaman {page_number}: {e}")
            break
        
    return data
 