import os, tempfile, unittest
from app import create_app

class ApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "t.db")
        self.client = create_app(self.db).test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_crud_and_persistence(self):
        r = self.client.post("/api/tasks", json={"title": "Write docs"})
        self.assertEqual(r.status_code, 201)
        url = f"/api/tasks/{r.json['id']}"
        self.assertEqual(self.client.patch(url, json={"status": "done"}).json["status"], "done")
        restarted = create_app(self.db).test_client()
        self.assertEqual(len(restarted.get("/api/tasks").json), 1)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_validation(self):
        for body in ({}, {"title": "  "}, {"title": 5}, {"title": "a", "status": "x"}, []):
            self.assertEqual(self.client.post("/api/tasks", json=body).status_code, 400, body)
