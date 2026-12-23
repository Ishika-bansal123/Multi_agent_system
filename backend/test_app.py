import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_research(self):
        result = {
            "search_results": "sources",
            "scraped_content": "evidence",
            "report": "report text",
            "feedback": "review",
        }
        with patch("app.run_research_pipeline", return_value=result) as pipeline:
            response = self.client.post("/research", json={"topic": "  Solar power  "})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(response.json()["report"], "report text")
        pipeline.assert_called_once_with("Solar power")

    def test_empty_topic(self):
        self.assertEqual(
            self.client.post("/research", json={"topic": "  "}).status_code, 400
        )

    def test_pipeline_failure(self):
        with patch("app.run_research_pipeline", side_effect=RuntimeError("test")):
            response = self.client.post("/research", json={"topic": "Solar power"})
        self.assertEqual(response.status_code, 502)
        self.assertIn("backend terminal", response.json()["detail"])

    def test_local_cors(self):
        response = self.client.options(
            "/research",
            headers={
                "Origin": "http://127.0.0.1:5173",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["access-control-allow-origin"], "http://127.0.0.1:5173"
        )


if __name__ == "__main__":
    unittest.main()
