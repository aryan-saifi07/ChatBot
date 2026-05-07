from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('chat/<int:conv_id>/', views.conversation_detail, name='conversation_detail'),
    path('api/send/', views.send_message, name='send_message'),
    path('api/new-conversation/', views.new_conversation, name='new_conversation'),
    path('api/conversations/', views.get_conversations, name='get_conversations'),
    path('api/delete/<int:conv_id>/', views.delete_conversation, name='delete_conversation'),
    path('api/retrain/', views.retrain_model, name='retrain_model'),
]
