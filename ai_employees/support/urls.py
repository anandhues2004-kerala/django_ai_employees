from django.urls import path
from . import views

urlpatterns = [
     path('chat/<int:order_id>/', views.chat, name="chat"),
     path('dashboard/',views.dashboard,name="dashboard"),
      path(
        'dashboard/<int:conversation_id>/',
        views.conversation_detailview,
        name="conversation_detailview"
    ),
    path('dashboard/strem/<int:conversation_id>/',views.coversation_stream,name="conversation_stream")
 
]
