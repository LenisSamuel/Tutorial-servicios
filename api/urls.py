from django.urls import path
from . import views

urlpatterns = [
    path('todos/', views.ToDoListCreate.as_view()),
    path('todos/<int:pk>/', views.ToDoRetrieveUpdateDestroy.as_view()),
    path('todos/<int:pk>/complete/', views.ToDoToggleComplete.as_view()),
    path('signup/', views.signup),
    path('login/', views.login),
]