
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


User = get_user_model()


class RegistrationTests(TestCase):
    def test_registration_creates_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            User.objects.filter(username="newuser").exists()
        )
        self.assertEqual(
            str(self.client.session["_auth_user_id"]),
            str(User.objects.get(username="newuser").pk),
        )

    def test_registration_rejects_mismatched_passwords(self):
        from django.contrib.auth.forms import UserCreationForm

        form = UserCreationForm(data={
            "username": "newuser",
            "password1": "StrongPassword123!",
            "password2": "DifferentPassword123!",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)

        self.assertFalse(
            User.objects.filter(username="newuser").exists()
        )

    def test_authenticated_user_cannot_register_again(self):
        user = User.objects.create_user(
            username="existing",
            password="StrongPassword123!",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("accounts:register"))

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            User.objects.filter(username="newuser").exists()
        )

    def test_login_works(self):
        User.objects.create_user(
            username="loginuser",
            password="StrongPassword123!",
        )

        response = self.client.post(
            reverse("login"),
            {
                "username": "loginuser",
                "password": "StrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_password_reset_sends_email(self):
        from django.core import mail

        User.objects.create_user(
            username="resetuser",
            email="reset@example.com",
            password="StrongPassword123!",
        )

        response = self.client.post(
            reverse("password_reset"),
            {"email": "reset@example.com"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("reset@example.com", mail.outbox[0].to)
