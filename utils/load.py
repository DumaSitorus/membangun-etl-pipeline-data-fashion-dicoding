from sqlalchemy import create_engine
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
 
def store_to_postgre(data, db_url):
    """Menyimpan data ke dalam tabel PostgreSQL.
    Fungsi ini menggunakan SQLAlchemy untuk menyimpan DataFrame ke dalam tabel 
    bernama `producttoscrape`. Jika tabel sudah ada, data baru akan ditambahkan 
    (append) tanpa menghapus data lama.

    Args:
        data (pandas.DataFrame): Data produk yang akan disimpan.
        db_url (str): URL koneksi PostgreSQL

    Returns:
        None

    Raises:
        Exception: Jika koneksi ke database gagal atau penyimpanan data tidak berhasil.
    """
    try:
        # Membuat engine database
        engine = create_engine(db_url)
        
        # Menyimpan data ke tabel 'bookstoscrape' jika tabel sudah ada, data akan ditambahkan (append)
        with engine.connect() as con:
            data.to_sql('producttoscrape', con=con, if_exists='append', index=False)
            print("Data berhasil ditambahkan!")
    
    except Exception as e:
        print(f"Terjadi kesalahan saat menyimpan data: {e}")

def store_to_csv(data, filename):
    """Menyimpan data ke dalam file CSV.
    Fungsi ini menyimpan DataFrame ke dalam file CSV tanpa menyertakan index.

    Args:
        data (pandas.DataFrame): Data yang akan disimpan.
        filename (str): Nama file CSV tujuan, misalnya "products.csv".

    Returns:
        None

    Raises:
        Exception: Jika terjadi kesalahan saat menyimpan data ke file CSV.
    """
    try:
        data.to_csv(filename, index=False)
        print(f"Data berhasil disimpan ke dalam file CSV: {filename}")
    except Exception as e:
        print(f"Terjadi kesalahan saat menyimpan data ke CSV: {e}")


# Lokasi file kredensial
SERVICE_ACCOUNT_FILE = './google-sheets-api.json'

# Scope untuk akses ke Google Sheets
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# Buat credential object
credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)

def store_to_spreadsheet(dataframe, spreadsheet_id, range_name):
    """Menyimpan data dari DataFrame ke Google Spreadsheet.
    Fungsi ini memanfaatkan Google Sheets API untuk memperbarui data 
    dalam range tertentu di sebuah spreadsheet. Data dari DataFrame 
    dikonversi menjadi list of lists sebelum dikirim ke Google Sheets.

    Args:
        dataframe (pandas.DataFrame): Data produk yang akan disimpan.
        spreadsheet_id (str): ID Google Spreadsheet tujuan.
        range_name (str): Range target di spreadsheet, contoh "Sheet1!A2".

    Returns:
        None

    Raises:
        Exception: Jika koneksi ke Google API gagal atau proses update tidak berhasil.
    """
    try:
        # Buat koneksi ke Google Sheets API
        service = build('sheets', 'v4', credentials=credentials)
        sheet = service.spreadsheets()

        # Konversi DataFrame ke list of lists
        values = dataframe.values.tolist()

        body = {
            'values': values
        }

        result = sheet.values().update(
            spreadsheetId=spreadsheet_id,
            range=range_name,
            valueInputOption='RAW',
            body=body
        ).execute()

        print(f"{result.get('updatedCells')} sel berhasil diperbarui di Google Spreadsheet.")
    
    except Exception as e:
        print(f"Terjadi kesalahan saat menyimpan ke Google Spreadsheet: {e}")