import pandas as pd
import pytest

from utils.transform import transform_to_DataFrame, transform_data

def test_transform_success():
    """Menguji bahwa data list of dict dapat dikonversi menjadi DataFrame 
    dengan kolom yang sesuai dan jumlah baris yang benar."""
    data = [
        {"Title": "Unknown Product", "Price": "$100.00", "Rating": "Rating: Invalid Rating", "Colors": "5 Colors", "Size": "Size: M", "Gender": "Gender: Men"},
        {"Title": "T-shirt", "Price": "$102.15", "Rating": "Rating: 3.9 / 5", "Colors": "3 Colors", "Size": "Size: M", "Gender": "Gender: Women"},
    ]
    df = transform_to_DataFrame(data)

    assert isinstance(df, pd.DataFrame)
    assert "Title" in df.columns
    assert len(df) == 2

def test_transform_failed_invalid_data():
    """Menguji bahwa fungsi transform_to_DataFrame melempar Exception
    ketika diberikan input yang bukan list/dict melainkan objek Dummy."""
    class Dummy:
        pass

    data = Dummy()  # tidak bisa dikonversi ke DataFrame

    with pytest.raises(Exception) as excinfo:
        transform_to_DataFrame(data)

    assert "Error saat mengubah data menjadi DataFrame" in str(excinfo.value)

def test_transform_data():
    """Menguji fungsi transform_data dengan data scrape yang masih memerkulan cleaning"""
    data = pd.DataFrame([{
        "Title": "T-shirt", 
        "Price": "$102.15", 
        "Rating": "Rating: ⭐ 3.9 / 5", 
        "Colors": "3 Colors", 
        "Size": "Size: M", 
        "Gender": "Gender: Women",
        "Timestamp": "2025-08-09 23:02:10.160589"
    }])

    result = transform_data(data, exchange_rate=16000)

    assert isinstance(result, pd.DataFrame)
    assert result.loc[0, "Title"] == "T-shirt"
    assert result.loc[0, "Price"] == 102.15*16000
    assert result.loc[0, "Rating"] == 3.9
    assert result.loc[0, "Colors"] == 3
    assert result.loc[0, "Size"] == "M"
    assert result.loc[0, "Gender"] == "Women"
    assert result.loc[0, "Timestamp"] == "2025-08-09 23:02:10"

def test_transform_filter_invalid():
    """Menguji fungsi transform_data untuk melakukan filter terhadap data 
    dengan invalid value terutama pada kolom Title, Price, dan Rating"""
    data = pd.DataFrame([
        {"Title": "Unknown Product", "Price": "$100.00", "Rating": "Rating: Invalid Rating", "Colors": "5 Colors", "Size": "Size: M", "Gender": "Gender: Men", "Timestamp": "2025-08-09 23:02:10.160589"},
        {"Title": "Pants 46", "Price": "Price Unavailable", "Rating": "Rating: ⭐ 3.6 / 5", "Colors": "8 Colors", "Size": "Size: S", "Gender": "Gender: Men", "Timestamp": "2025-08-09 23:02:15.665570"},
        {"Title": "T-shirt 122", "Price": "$122.62", "Rating": "Rating: Not Rated", "Colors": "8 Colors", "Size": "Size: S", "Gender": "Gender: Men", "Timestamp": "2025-08-09 23:02:15.665570"},
    ])

    result = transform_data(data, 16000)
    assert result.empty

def test_transform_data_raise_exception():
    """Menguji fungsi transform data dapat mengembalikan exception apabila 
    data yang akan ditransformasi memiliki nilai yang tidak sesuai"""
    data = pd.DataFrame([{
        "Title": "Shirt",
        "Price": "abc",  # invalid price
        "Rating": "Rating: 4.5 / 5",
        "Colors": "2 Colors",
        "Size": "Size: S",
        "Gender": "Gender: Men",
        "Timestamp": "2025-08-09 23:02:10"
    }])

    with pytest.raises(Exception) as excinfo:
        transform_data(data, 15000)

    assert "Terjadi error pada proses transformasi data:" in str(excinfo.value)
