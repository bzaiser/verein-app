from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from cal_kit.models import CalendarEvent
from domain_kit.models import Document, Person
from list_kit.models import Collection, Entry
from site_kit.models import PublicPage, SiteConfig


@login_required
def dashboard_view(request):
    now = timezone.now()
    site_config = SiteConfig.get_solo()
    public_pages_count = PublicPage.objects.filter(is_published=True).count()
    news_count = Entry.objects.filter(
        collection__template__slug="news-aktuelles",
        visibility="public",
    ).count()
    upcoming_events_count = CalendarEvent.objects.filter(
        is_public=True,
        start_at__gte=now,
    ).count()
    public_persons_count = Person.objects.filter(is_public=True).count()
    public_docs_count = Document.objects.filter(is_public=True).count()
    inbox_count = Entry.objects.filter(
        collection__template__slug="kontakt-anfragen",
        is_completed=False,
    ).count()
    collections_count = Collection.objects.count()
    return render(
        request,
        "dashboard.html",
        {
            "site_config": site_config,
            "public_pages_count": public_pages_count,
            "news_count": news_count,
            "upcoming_events_count": upcoming_events_count,
            "public_persons_count": public_persons_count,
            "public_docs_count": public_docs_count,
            "inbox_count": inbox_count,
            "collections_count": collections_count,
        },
    )
