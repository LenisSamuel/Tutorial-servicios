from rest_framework import generics, permissions
from .serializers import ToDoSerializer
from todo.models import ToDo

from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from rest_framework.parsers import JSONParser
from django.contrib.auth import authenticate
from django.db import IntegrityError

class ToDoListCreate(generics.ListCreateAPIView):
    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ToDo.objects.filter(user=self.request.user).order_by('-created')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ToDoRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ToDo.objects.filter(user=self.request.user)

class ToDoToggleComplete(generics.UpdateAPIView):
    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ToDo.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        todo = serializer.instance
        todo.completed = not todo.completed
        todo.save()

@csrf_exempt
def signup(request):
    if request.method == 'POST':
        try:
            data = JSONParser().parse(request)

            user = User.objects.create_user(
                username=data['username'],
                password=data['password']
            )
            user.save()

            token = Token.objects.create(user=user)

            return JsonResponse({'token': str(token)}, status=201)

        except IntegrityError:
            return JsonResponse(
                {'error': 'username already taken'},
                status=400
            )

@csrf_exempt
def login(request):
    if request.method == 'POST':
        data = JSONParser().parse(request)

        user = authenticate(
            request,
            username=data['username'],
            password=data['password']
        )

        if user is None:
            return JsonResponse(
                {'error': 'invalid credentials'},
                status=400
            )

        token, _ = Token.objects.get_or_create(user=user)

        return JsonResponse({'token': str(token)}, status=201)