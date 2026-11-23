from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from list_kit.models import Collection, Entry
from notify_kit.models import Notification
from seed_kit.registry import run_seeders


class VereinAppTests(TestCase):
    def setUp(self):
        run_seeders(count=3)

    def test_seeder_is_idempotent(self):
        run_seeders(count=3)
        self.assertEqual(Collection.objects.filter(slug="vereinsnews").count(), 1)
        self.assertEqual(Collection.objects.filter(slug="kontakt-postfach").count(), 1)

    def test_public_routes_render_without_login(self):
        for url in ["/", "/seite/ueber-uns/", "/seite/kontakt/", "/news/", "/termine/", "/impressum/", "/datenschutz/", "/sitemap.xml", "/robots.txt"]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, msg=f"Failed for {url}")
        self.assertContains(self.client.get("/"), "SV Musterstadt 1924 e.V.")

    def test_internal_app_requires_login_and_renders_dashboard(self):
        resp = self.client.get("/app/")
        self.assertEqual(resp.status_code, 302)

        User = get_user_model()
        user = User.objects.create_user(username="member", password="secret")
        self.client.force_login(user)
        resp = self.client.get("/app/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Vereinsverwaltung")

    def test_public_contact_form_creates_entry_and_staff_notification(self):
        inbox = Collection.objects.get(slug="kontakt-postfach")
        url = reverse("list_kit:public_submit", args=[inbox.pk])
        resp = self.client.post(
            url,
            {
                "title": "Mitgliedsantrag Jugend",
                "cf_name": "Max Mustermann",
                "cf_email": "max@example.com",
                "cf_nachricht": "Bitte um Unterlagen.",
                "next": "/seite/kontakt/",
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Entry.objects.filter(collection=inbox, title="Mitgliedsantrag Jugend").exists())
        self.assertTrue(Notification.objects.filter(topic="list_kit.submission").exists())
