from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from cal_kit.models import CalendarEvent
from domain_kit.models import Person
from list_kit.models import Collection, Entry, ListTemplate
from list_kit.services import seed_default_templates
from seed_kit.registry import register_seeder
from site_kit.models import PageBlock, PublicPage, SiteConfig


def seed_verein_demo(count: int = 5):
    User = get_user_model()
    admin_user, _ = User.objects.get_or_create(
        username="vorstand",
        defaults={
            "email": "vorstand@sv-musterstadt.de",
            "first_name": "Vorstand",
            "last_name": "SV Musterstadt",
            "is_staff": True,
            "is_superuser": True,
        },
    )

    cfg = SiteConfig.get_solo()
    cfg.site_name = "SV Musterstadt 1924 e.V."
    cfg.tagline = "Sport, Gemeinschaft & Nachwuchsförderung seit 1924"
    cfg.contact_email = "kontakt@sv-musterstadt.de"
    cfg.imprint_text = (
        "SV Musterstadt 1924 e.V.\n"
        "Sportplatzweg 12, 12345 Musterstadt\n"
        "Vertreten durch den Vorstand: Anna Müller, Bernd Weber\n"
        "Vereinsregister: Amtsgericht Musterstadt, VR 1924"
    )
    cfg.privacy_text = (
        "Wir verarbeiten personenbezogene Daten ausschließlich im Rahmen der "
        "Vereinsverwaltung und zur Bearbeitung von Kontaktanfragen gemäß DSGVO."
    )
    cfg.member_login_url = "/accounts/login/"
    cfg.member_app_url = "/app/"
    cfg.save()

    seed_default_templates()
    news_tpl = ListTemplate.objects.get(slug="news-aktuelles")
    inbox_tpl = ListTemplate.objects.get(slug="kontakt-anfragen")

    news_col, _ = Collection.objects.get_or_create(
        slug="vereinsnews",
        defaults={
            "title": "Vereinsnews",
            "template": news_tpl,
            "owner": admin_user,
            "is_public": True,
            "allow_public_submit": False,
        },
    )
    if not news_col.is_public:
        news_col.is_public = True
        news_col.save(update_fields=["is_public"])

    inbox_col, _ = Collection.objects.get_or_create(
        slug="kontakt-postfach",
        defaults={
            "title": "Kontaktanfragen",
            "template": inbox_tpl,
            "owner": admin_user,
            "is_public": True,
            "allow_public_submit": True,
        },
    )
    if not (inbox_col.is_public and inbox_col.allow_public_submit):
        inbox_col.is_public = True
        inbox_col.allow_public_submit = True
        inbox_col.save(update_fields=["is_public", "allow_public_submit"])

    news_items = [
        (
            "Sommerfest 2026 auf dem Vereinsgelände",
            "Am letzten Samstag im Juli feiern wir gemeinsam mit allen Abteilungen.",
            True,
        ),
        (
            "Neue Trainingszeiten der Jugendabteilung",
            "Ab sofort trainiert die U13 dienstags und donnerstags ab 17:00 Uhr.",
            False,
        ),
        (
            "Sanierung des Kunstrasenplatzes abgeschlossen",
            "Unser Hauptplatz erstrahlt in neuem Grün und ist wieder freigegeben.",
            False,
        ),
    ]
    for title, notes, pinned in news_items[: max(1, min(count, len(news_items)))]:
        Entry.objects.get_or_create(
            collection=news_col,
            title=title,
            defaults={
                "notes": notes,
                "visibility": "public",
                "is_pinned": pinned,
                "publish_at": timezone.now() - timedelta(days=1),
                "custom_data_json": {
                    "zusammenfassung": notes,
                    "inhalt": f"## {title}\n\n{notes}\n\nWir freuen uns auf zahlreiche Besucher.",
                    "autor": "Vorstand",
                },
            },
        )

    now = timezone.now()
    events_data = [
        ("Jahreshauptversammlung 2026", now + timedelta(days=7), "Vereinsheim, Großer Saal"),
        ("Heimspiel 1. Mannschaft", now + timedelta(days=14), "Stadion am Sportplatzweg"),
        ("Schnuppertag Jugend", now + timedelta(days=21), "Trainingsplatz B"),
    ]
    for title, start_at, location in events_data[: max(1, min(count, len(events_data)))]:
        CalendarEvent.objects.get_or_create(
            user=admin_user,
            title=title,
            defaults={
                "start_at": start_at,
                "end_at": start_at + timedelta(hours=2),
                "location": location,
                "is_public": True,
            },
        )

    board_members = [
        ("Anna", "Müller", "1. Vorsitzende", "vorsitz@sv-musterstadt.de"),
        ("Bernd", "Weber", "Schatzmeister", "kasse@sv-musterstadt.de"),
        ("Clara", "Schmidt", "Jugendleitung", "jugend@sv-musterstadt.de"),
    ]
    for first, last, role, email in board_members[: max(1, min(count, len(board_members)))]:
        Person.objects.get_or_create(
            first_name=first,
            last_name=last,
            defaults={
                "job_title": role,
                "email": email,
                "is_public": True,
            },
        )

    home_page, _ = PublicPage.objects.get_or_create(
        slug="startseite",
        defaults={
            "title": "Startseite",
            "is_home": True,
            "is_published": True,
            "show_in_nav": True,
            "menu_order": 1,
        },
    )
    if not home_page.blocks.exists():
        PageBlock.objects.create(
            page=home_page,
            block_type="hero",
            title="Willkommen beim SV Musterstadt 1924 e.V.",
            subtitle="Sport, Gemeinschaft & Nachwuchsförderung seit über 100 Jahren.",
            cta_label="Zu den Terminen",
            cta_url="/termine/",
            position=1,
            is_visible=True,
        )
        PageBlock.objects.create(
            page=home_page,
            block_type="stats_bar",
            title="Unser Verein in Zahlen",
            config_json={
                "stats": [
                    {"value": "480", "label": "Mitglieder"},
                    {"value": "6", "label": "Abteilungen"},
                    {"value": "1924", "label": "Gründungsjahr"},
                ]
            },
            position=2,
            is_visible=True,
        )
        PageBlock.objects.create(
            page=home_page,
            block_type="news_feed",
            title="Aktuelle Vereinsnews",
            config_json={"limit": 3, "collection_slug": "vereinsnews"},
            position=3,
            is_visible=True,
        )
        PageBlock.objects.create(
            page=home_page,
            block_type="upcoming_events",
            title="Nächste Termine",
            config_json={"limit": 3},
            position=4,
            is_visible=True,
        )

    about_page, _ = PublicPage.objects.get_or_create(
        slug="ueber-uns",
        defaults={
            "title": "Über uns",
            "is_home": False,
            "is_published": True,
            "show_in_nav": True,
            "menu_order": 2,
        },
    )
    if not about_page.blocks.exists():
        PageBlock.objects.create(
            page=about_page,
            block_type="text_image",
            title="Tradition & Moderne",
            body="Seit 1924 steht der SV Musterstadt für fairen Sport und lebendige Vereinsarbeit.",
            position=1,
            is_visible=True,
        )
        PageBlock.objects.create(
            page=about_page,
            block_type="people_grid",
            title="Unser Vorstand",
            position=2,
            is_visible=True,
        )

    contact_page, _ = PublicPage.objects.get_or_create(
        slug="kontakt",
        defaults={
            "title": "Kontakt",
            "is_home": False,
            "is_published": True,
            "show_in_nav": True,
            "menu_order": 3,
        },
    )
    if not contact_page.blocks.exists():
        PageBlock.objects.create(
            page=contact_page,
            block_type="public_form",
            title="Schreiben Sie uns",
            subtitle="Ihre Nachricht geht direkt an unseren Vorstand.",
            config_json={"collection_slug": "kontakt-postfach"},
            position=1,
            is_visible=True,
        )

    return {"created_or_updated": True, "site": cfg.site_name}


register_seeder("verein_demo", seed_verein_demo, order=50)
