from django.urls import path
from app.api.viewsets.interaction import LogInteraction

urlpatterns = [
    path('interaction', LogInteraction.as_view(), name='log-interaction'),
]