from django.urls import path
from .views import ExtractEntitiesView

urlpatterns = [
    path('api/extract-entities/', ExtractEntitiesView.as_view(), name='extract-entities'),
]
