import unittest
import os
import sys

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import init_db, get_db_connection, DB_NAME
from utils.pdf_generator import PDFGenerator

class TestLogic(unittest.TestCase):
    def setUp(self):
        # Use a temporary DB for testing (or just checking if init works)
        # For simplicity in this environment, we just check connections
        if not os.path.exists(DB_NAME):
            init_db()

    def test_database_connection(self):
        conn = get_db_connection()
        self.assertIsNotNone(conn)
        conn.close()

    def test_pdf_generation(self):
        generator = PDFGenerator(output_dir="test_documents")
        
        invoice_data = {"id": 999, "date": "2023-01-01", "price": 15000}
        client_data = {"name": "John Doe", "address": "123 Street"}
        vehicle_data = {"brand": "TestBrand", "model": "TestModel", "year": 2022, "mileage": 10000}
        company_settings = {"company_name": "Test Corp"}
        
        filepath = generator.generate_invoice(invoice_data, client_data, vehicle_data, company_settings)
        self.assertTrue(os.path.exists(filepath))
        
        # Cleanup
        if os.path.exists(filepath):
            os.remove(filepath)
        if os.path.exists("test_documents"):
            os.rmdir("test_documents")

if __name__ == '__main__':
    unittest.main()
