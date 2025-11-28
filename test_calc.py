import unittest
from calc import app

class CalculatorTest(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()

    def test_successful_calculation(self):
        response = self.app.post('/', data={'expression': '2 + 2'})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Result: 4', response.data)

    def test_invalid_expression(self):
        response = self.app.post('/', data={'expression': '1 / 0'})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Error:', response.data)

    def test_malicious_expression(self):
        response = self.app.post('/', data={'expression': '__import__("os").system("echo pwned")'})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Error:', response.data)

if __name__ == '__main__':
    unittest.main()
