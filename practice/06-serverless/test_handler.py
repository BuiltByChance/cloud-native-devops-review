import json
import unittest
from handler import lambda_handler

class TestEndpoint(unittest.TestCase):
    def test_gateway_payload_v2(self):
        for key, verb, expected in [
            ("17","GET",200), ("abc","GET",400), ("18","GET",404),
            (None,"GET",400), ("17","PUT",405), ("17","GET",200)
        ]:
            event = {"version":"2.0","requestContext":{"http":{"method":verb}},
                     "pathParameters":{"id":key} if key is not None else None}
            response = lambda_handler(event, None)
            self.assertEqual(expected, response["statusCode"])
            body = json.loads(response["body"])
            if expected == 200:
                self.assertEqual("Blue Sea", body["title"])
            else:
                self.assertIn("error", body)

if __name__ == "__main__":
    unittest.main()
