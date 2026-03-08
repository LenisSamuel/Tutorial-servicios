from rest_framework import generics, permissions
from .serializers import ToDoSerializer, ToDoToggleCompleteSerializer
from todo.models import ToDo

from django.db import IntegrityError
from django.contrib.auth.models import User
from rest_framework.parsers import JSONParser
from rest_framework.authtoken.models import Token
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate


class ToDoListCreate(generics.ListCreateAPIView):

    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return ToDo.objects.filter(user=user).order_by('-created')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ToDoRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return ToDo.objects.filter(user=user)


class ToDoToggleComplete(generics.UpdateAPIView):

    serializer_class = ToDoToggleCompleteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return ToDo.objects.filter(user=user)

    def perform_update(self, serializer):
        serializer.instance.completed = not serializer.instance.completed
        serializer.save()


@csrf_exempt
def signup(request):

    if request.method == 'POST':

        try:

            data = JSONParser().parse(request)

            username = data.get('username')
            password = data.get('password')

            if not username or not password:
                return JsonResponse(
                    {'error': 'username and password required'},
                    status=400
                )

            user = User.objects.create_user(
                username=username,
                password=password
            )

            token = Token.objects.create(user=user)

            return JsonResponse({'token': str(token)}, status=201)

        except IntegrityError:

            return JsonResponse(
                {'error': 'username already exists'},
                status=400
            )

    return JsonResponse(
        {'message': 'Use POST with username and password'},
        status=405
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

        token, created = Token.objects.get_or_create(user=user)

        return JsonResponse({'token': str(token)}, status=200)

    return JsonResponse(
        {'message': 'Use POST with username and password'},
        status=405
    )