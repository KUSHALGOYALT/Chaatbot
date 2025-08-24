from django.urls import path
from .views import ChatbotQueryView

urlpatterns = [
    path("api/chat/", ChatbotQueryView.as_view(), name="chat_api"),
]
