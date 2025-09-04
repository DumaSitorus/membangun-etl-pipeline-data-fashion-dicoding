import pandas as pd
 
def transform_to_DataFrame(data):
    """Mengubah data menjadi DataFrame.

    Args:
        data (list[dict]): Data yang akan dikonversi menjadi DataFrame, yaitu data hasil scraping produk.
    Returns:
        pandas.DataFrame: Data yang sudah dikonversi ke dalam bentuk DataFrame.
    Raises:
        Exception: Jika data tidak bisa dikonversi menjadi DataFrame.
    """
    try:
        df = pd.DataFrame(data)
        return df

    except Exception as e:
        raise Exception(f"Error saat mengubah data menjadi DataFrame: {e}") from e
 
def transform_data(data, exchange_rate):
    """Melakukan transformasi data produk untuk pembersihan data hasil scraping
    Fungsi ini melakukan serangkaian transformasi terhadap DataFrame produk:
    - Menghapus/memfilter baris dengan nilai tidak valid pada kolom Title, Price, dan Rating.
    - Membersihkan kolom Price dengan menghapus simbol mata uang, mengubah tipe data, dan mengonversi mata uang ke Rupiah.
    - Mengekstrak nilai numerik dari Rating, Colors, dan menangani missing values.
    - Membersihkan kolom Size dan Gender dari label tambahan.
    - Memformat kolom Timestamp ke format string standar.

    Args:
        data (pandas.DataFrame): DataFrame mentah hasil scraping yang berisi data produk.
        exchange_rate (float): Nilai tukar untuk mengonversi harga USD ke IDR.

    Returns:
        pandas.DataFrame: DataFrame yang sudah dibersihkan dan ditransformasikan,
        dengan kolom yang sudah terstandardisasi:
            - Title (str)
            - Price (float, dalam rupiah)
            - Rating (float)
            - Colors (int)
            - Size (str)
            - Gender (str)
            - Timestamp (str, format '%Y-%m-%d %H:%M:%S')

    Raises:
        Exception: Jika terjadi kesalahan pada proses transformasi.
    """
    try:
        df_cleaned = data.copy()

        # Filter invalid data
        df_cleaned = df_cleaned[
            (df_cleaned['Title'] != 'Unknown Product') &
            (df_cleaned['Price'] != 'Price Unavailable') & 
            (df_cleaned['Rating'] != 'Rating: Not Rated')
        ].reset_index(drop=True)

        # Price
        price_str = (
            df_cleaned['Price']
            .astype(str)
            .str.replace(r'[^0-9.]', '', regex=True)
        )
        price_usd = price_str.astype(float)
        df_cleaned = df_cleaned.assign(
            Price = (price_usd * exchange_rate)
        )

        # Rating
        df_cleaned['Rating'] = pd.to_numeric(
            df_cleaned['Rating'].str.extract(r'(\d+\.\d+)')[0], errors='coerce'
        ).fillna(0).astype(float)

        # Colors
        df_cleaned['Colors'] = pd.to_numeric(
            df_cleaned['Colors'].str.extract(r'(\d+)')[0], errors='coerce'
        ).fillna(0).astype(int)

        # Size
        df_cleaned['Size'] = df_cleaned['Size'].fillna('').str.replace('Size: ', '', regex=True)

        # Gender
        df_cleaned['Gender'] = df_cleaned['Gender'].fillna('').str.replace('Gender: ', '', regex=True)

        # Timestamp
        df_cleaned['Timestamp'] = pd.to_datetime(df_cleaned['Timestamp'], errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')

        return df_cleaned

    except ValueError as e:
        raise Exception(f"Terjadi error pada proses transformasi data: {e}") from e
