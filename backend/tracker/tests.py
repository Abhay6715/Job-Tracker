from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class AccessTests(APITestCase):
    def test_users_cannot_see_each_others_data(self):
        a, b = User.objects.create_user("a"), User.objects.create_user("b")
        self.client.force_authenticate(a)
        made = self.client.post("/api/applications/", {"company": "Acme", "role": "Dev"}).data
        self.client.force_authenticate(b)
        self.assertEqual(self.client.get("/api/applications/").data, [])
        res = self.client.post("/api/rounds/", {"application": made["id"], "name": "HR", "date": "2027-01-05"})
        self.assertEqual(res.status_code, 400)

    def test_login_is_required(self):
        self.assertEqual(self.client.get("/api/applications/").status_code, 401)
