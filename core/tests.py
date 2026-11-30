from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class RegistrationTests(TestCase):
    def setUp(self):
        self.registration_data = {
            "first_name": "Test",
            "last_name": "User",
            "email": "newuser@example.com",
            "username": "newuser",
            "password1": "StrongPass!9274",
            "password2": "StrongPass!9274",
        }

    def test_registration_creates_user_and_redirects(self):
        response = self.client.post(reverse("register"), self.registration_data)

        self.assertRedirects(response, reverse("login"))
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_duplicate_username_shows_validation_error(self):
        User.objects.create_user(username="newuser", password="ExistingPass!9274")

        response = self.client.post(reverse("register"), self.registration_data)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A user with that username already exists.")

    def test_mismatched_passwords_show_validation_error(self):
        data = self.registration_data.copy()
        data["password2"] = "DifferentPass!9274"

        response = self.client.post(reverse("register"), data)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The two password fields didn’t match.")
