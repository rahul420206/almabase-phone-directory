# app/api/router/urls.py
from app.api.router.user import urlpatterns as user_urls
from app.api.router.scam import urlpatterns as scam_urls
from app.api.router.search import urlpatterns as search_urls
from app.api.router.contact import urlpatterns as contact_urls
from app.api.router.interaction import urlpatterns as interaction_urls
from app.api.router.dashboard import urlpatterns as dashboard_urls

urlpatterns = [
    *user_urls,
    *scam_urls,
    *search_urls,
    *contact_urls,
    *interaction_urls,
    *dashboard_urls,
]