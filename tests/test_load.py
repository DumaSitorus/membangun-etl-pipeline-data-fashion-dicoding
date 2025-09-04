import pandas as pd
import pytest
from unittest.mock import patch, MagicMock

from utils.load import store_to_postgre, store_to_csv, store_to_spreadsheet

@pytest.fixture
def sample_df():
    """Menyediakan DataFrame contoh untuk keperluan pengujian fungsi penyimpanan."""
    return pd.DataFrame({
        "Title": ["Hoodie", "T-shirt"], 
        "Price": [1634400, 7950080], 
        "Rating": [3.9, 4.8], 
        "Colors": [3,5], 
        "Size": ["M", "S"], 
        "Gender": ["Men", "Women"],
        "Timestamp":["2025-08-09 23:02:10","2025-08-09 23:02:12"]
    })

@patch("pandas.DataFrame.to_sql")
@patch("utils.load.create_engine")
def test_store_to_postgre_success(mock_engine, mock_to_sql, sample_df, capsys):
    """Menguji penyimpanan data ke PostgreSQL berhasil tanpa error."""

    mock_conn = MagicMock()
    mock_engine.return_value.connect.return_value.__enter__.return_value = mock_conn
    store_to_postgre(sample_df, "postgresql://user:pass@localhost:5432/dbtest")

    mock_to_sql.assert_called_once_with(
        "producttoscrape",
        con=mock_conn,
        if_exists="append",
        index=False
    )

    captured = capsys.readouterr()
    assert "Data berhasil ditambahkan!" in captured.out

@patch("utils.load.create_engine", side_effect=Exception("DB Error"))
def test_store_to_postgre_failed(mock_engine, sample_df, capsys):
    """Menguji bahwa fungsi store_to_postgre menampilkan pesan error saat koneksi gagal."""

    store_to_postgre(sample_df, "invalid-url")
    captured = capsys.readouterr()
    assert "Terjadi kesalahan saat menyimpan data:" in captured.out

@patch("pandas.DataFrame.to_csv")
def test_store_to_csv_success(mock_to_csv, sample_df, capsys):
    """Menguji penyimpanan data ke file CSV berhasil tanpa error."""

    store_to_csv(sample_df, "test.csv")
    mock_to_csv.assert_called_once_with("test.csv", index=False)

    captured = capsys.readouterr()
    assert "Data berhasil disimpan ke dalam file CSV:" in captured.out

@patch("pandas.DataFrame.to_csv", side_effect=Exception("Write Error"))
def test_store_to_csv_failed(mock_to_csv, sample_df, capsys):
    """Menguji bahwa fungsi store_to_csv menampilkan pesan error saat gagal menulis file."""

    store_to_csv(sample_df, "test.csv")
    captured = capsys.readouterr()
    assert "Terjadi kesalahan saat menyimpan data ke CSV:" in captured.out

@patch("utils.load.build")
def test_store_to_spreadsheet_success(mock_build, sample_df, capsys):
    """Menguji penyimpanan data ke Google Spreadsheet berhasil tanpa error."""

    mock_service = MagicMock()
    mock_build.return_value.spreadsheets.return_value = mock_service
    mock_service.values.return_velue.update.return_value.execute.return_value = {
        "updateCells" : 4
    }

    store_to_spreadsheet(sample_df, "spreadheet_id", "Sheet1!A2")

    mock_service.values.return_value.update.assert_called_once()
    captured = capsys.readouterr()
    assert "sel berhasil diperbarui di Google Spreadsheet." in captured.out

@patch("utils.load.build", side_effect=Exception("API Error"))
def test_store_to_spreadsheet_failed(mock_build, sample_df, capsys):
    """Menguji bahwa fungsi store_to_spreadsheet menampilkan pesan error saat API gagal."""
    
    store_to_spreadsheet(sample_df, "spreadsheet_id", "Sheet1!A2")
    captured = capsys.readouterr()
    assert "Terjadi kesalahan saat menyimpan ke Google Spreadsheet:" in captured.out

