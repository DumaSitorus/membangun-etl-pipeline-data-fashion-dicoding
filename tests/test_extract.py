import unittest
from unittest.mock import patch, MagicMock
import requests
from bs4 import BeautifulSoup
import datetime

from utils.extract import fetching_content, extract_product_data, scrape_product

class TestExtract(unittest.TestCase):

    @patch("utils.extract.requests.Session.get")
    def test_fetching_content_success(self, mock_get):
        """Menguji fetching_content mengembalikan HTML valid saat URL berhasil diakses."""
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = b"""
            <div class="product-details">
                <h3 class="product-title">Pants 22</h3>
                <div class="price-container"><span class="price">$269.98</span></div>
                <p style="font-size: 14px; color: #777;">Rating: 4.9 / 5</p>
                <p style="font-size: 14px; color: #777;">3 Colors</p>
                <p style="font-size: 14px; color: #777;">Size: M</p>
                <p style="font-size: 14px; color: #777;">Gender: Men</p>
            </div>
        """
        mock_get.return_value = mock_response

        result = fetching_content("https://fashion-studio.dicoding.dev/")
        self.assertIsNotNone(result)
        self.assertIn(b"Pants 22", result)

    @patch("builtins.print")
    @patch("utils.extract.requests.Session.get")
    def test_fetching_content_exception(self, mock_get, mock_print):
        """Menguji fetching_content mengembalikan None dan menampilkan error saat request gagal."""
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        result = fetching_content("https://fashion-studio.dicoding.dev/")
        self.assertIsNone(result)

        mock_print.assert_called_once()
        args, kwargs = mock_print.call_args
        self.assertIn("Terjadi kesalahan ketika melakukan requests terhadap", args[0])

    def test_extract_product_data_success(self):
        """Menguji extract_product_data berhasil mengekstrak semua field dari HTML valid."""
        html = """
        <div class="collection-card">
            <div style="position: relative;">
                <img src="https://picsum.photos/280/350?random=22" class="collection-image" alt="Pants 22">
                
            </div>
            <div class="product-details">
                <h3 class="product-title">Pants 22</h3>
                <div class="price-container"><span class="price">$269.98</span></div>
                <p style="font-size: 14px; color: #777;">Rating: 4.9 / 5</p>
                <p style="font-size: 14px; color: #777;">3 Colors</p>
                <p style="font-size: 14px; color: #777;">Size: M</p>
                <p style="font-size: 14px; color: #777;">Gender: Men</p>
            </div>
        </div>
        """
        element = BeautifulSoup(html, "html.parser")

        result = extract_product_data(element)

        self.assertEqual(result["Title"], "Pants 22")
        self.assertEqual(result["Price"], "$269.98")
        self.assertEqual(result["Rating"], "Rating: 4.9 / 5")
        self.assertEqual(result["Colors"], "3 Colors")
        self.assertEqual(result["Size"], "Size: M")
        self.assertEqual(result["Gender"], "Gender: Men")
        self.assertIsInstance(result["Timestamp"], datetime.datetime)

    def test_extract_product_data_exception(self):
        """Menguji extract_product_data menangani input tidak valid dan mengembalikan default N/A."""
        element = None
        result = extract_product_data(element)

        self.assertEqual(result["Title"], "N/A")
        self.assertEqual(result["Price"], "N/A")
        self.assertEqual(result["Rating"], "N/A")
        self.assertEqual(result["Colors"], "N/A")
        self.assertEqual(result["Size"], "N/A")
        self.assertEqual(result["Gender"], "N/A")
        self.assertIn("Error", result)
        self.assertIsInstance(result["Timestamp"], datetime.datetime)

    @patch("utils.extract.extract_product_data")
    @patch("utils.extract.fetching_content")
    def test_scrape_success_single_page(self, mock_fetching_content, mock_extract_product_data):
        """Menguji scrape_product berhasil mengekstrak data dari satu halaman."""
        html = """
            <div class="collection-card">
                <div style="position: relative;">
                    <img src="https://picsum.photos/280/350?random=22" class="collection-image" alt="Pants 22">
                    
                </div>
                <div class="product-details">
                    <h3 class="product-title">Pants 22</h3>
                    <div class="price-container"><span class="price">$269.98</span></div>
                    <p style="font-size: 14px; color: #777;">Rating: 4.9 / 5</p>
                    <p style="font-size: 14px; color: #777;">3 Colors</p>
                    <p style="font-size: 14px; color: #777;">Size: M</p>
                    <p style="font-size: 14px; color: #777;">Gender: Men</p>
                </div>
            </div>
        """

        mock_fetching_content.return_value = html.encode("utf-8")
        mock_extract_product_data.return_value = {
            "Title": "Pants 22",
            "Price": "$269.98",
            "Rating": "Rating: 4.9 / 5",
            "Colors": "3 Colors",
            "Size": "Size: M",
            "Gender": "Gender: Men",
        }

        result = scrape_product("https://fashion-studio.dicoding.dev/page/{}", start_page=1, delay=0)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["Title"], "Pants 22")

    @patch("utils.extract.extract_product_data")
    @patch("utils.extract.fetching_content")
    def test_scrape_success_multi_page(self, mock_fetching_content, mock_extract_product_data):
        """Menguji scrape_product berhasil mengekstrak data dari beberapa halaman."""
        html_page1 = """
            <div class="collection-card">
                <div style="position: relative;">
                    <img src="https://picsum.photos/280/350?random=22" class="collection-image" alt="Pants 22">
                    
                </div>
                <div class="product-details">
                    <h3 class="product-title">Unknown Product</h3>
                    <div class="price-container"><span class="price">$100.00</span></div>
                    <p style="font-size: 14px; color: #777;">Rating: Invalid Rating</p>
                    <p style="font-size: 14px; color: #777;">5 Colors</p>
                    <p style="font-size: 14px; color: #777;">Size: M</p>
                    <p style="font-size: 14px; color: #777;">Gender: Men</p>
                </div>
            </div>
            <li class="page-item next"><a href="#">Next</a></li>
        """

        html_page2 = """
            <div class="collection-card">
                <div style="position: relative;">
                    <img src="https://picsum.photos/280/350?random=22" class="collection-image" alt="Pants 22">
                    
                </div>
                <div class="product-details">
                    <h3 class="product-title">T-shirt</h3>
                    <div class="price-container"><span class="price">$102.15</span></div>
                    <p style="font-size: 14px; color: #777;">Rating: 3.9 / 5</p>
                    <p style="font-size: 14px; color: #777;">3 Colors</p>
                    <p style="font-size: 14px; color: #777;">Size: M</p>
                    <p style="font-size: 14px; color: #777;">Gender: Women</p>
                </div>
            </div>
        """

        mock_fetching_content.side_effect = [
            html_page1.encode("utf-8"),
            html_page2.encode("utf-8"),
        ]
        
        mock_extract_product_data.side_effect = [
            {"Title": "Unknown Product", "Price": "$100.00", "Rating": "Rating: Invalid Rating", "Colors": "5 Colors", "Size": "Size: M", "Gender": "Gender: Men"},
            {"Title": "T-shirt", "Price": "$102.15", "Rating": "Rating: 3.9 / 5", "Colors": "3 Colors", "Size": "Size: M", "Gender": "Gender: Women"},
        ]

        result = scrape_product("https://fashion-studio.dicoding.dev/page{}", start_page=1, delay=0)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["Title"], "Unknown Product")
        self.assertEqual(result[1]["Title"], "T-shirt")

    @patch("utils.extract.fetching_content")
    def test_scrape_product_fetching_none(self, mock_fetching_content):
        """Menguji scrape_product berhenti dan mengembalikan list kosong saat fetching_content None."""
        
        mock_fetching_content.return_value = None
        
        result = scrape_product("https://fashion-studio.dicoding.dev/page/{}", start_page=1, delay=0)
        
        self.assertEqual(result, [])

    @patch("builtins.print")
    @patch("utils.extract.fetching_content")
    def test_scrape_product_general_exception(self, mock_fetching_content, mock_print):
        """Menguji scrape_product menampilkan error dan mengembalikan list kosong saat exception umum."""
        mock_fetching_content.side_effect = Exception("Unexpected Error")

        result = scrape_product("https://fashion-studio.dicoding.dev/page/{}", start_page=1, delay=0)
        
        self.assertEqual(result, [])
        mock_print.assert_any_call("Error saat scraping halaman 1: Unexpected Error")

    @patch("builtins.print")
    @patch("utils.extract.fetching_content")
    def test_scrape_product_connection_error(self, mock_fetching_content, mock_print):
        """Menguji scrape_product menampilkan pesan 'Koneksi gagal' saat terjadi ConnectionError."""
        mock_fetching_content.side_effect = requests.exceptions.ConnectionError("Conn Error")

        result = scrape_product("https://fashion-studio.dicoding.dev/page/{}", start_page=1, delay=0)
        
        self.assertEqual(result, [])
        mock_print.assert_any_call("Koneksi gagal")

    @patch("builtins.print")
    @patch("utils.extract.fetching_content")
    def test_scrape_product_timeout_error(self, mock_fetching_content, mock_print):
        """Menguji scrape_product menampilkan pesan 'Request timeout' saat terjadi TimeoutError."""
        mock_fetching_content.side_effect = TimeoutError("Timeout")

        result = scrape_product("https://fashion-studio.dicoding.dev/page/{}", start_page=1, delay=0)
        
        self.assertEqual(result, [])
        mock_print.assert_any_call("Request timeout")
