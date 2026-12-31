from rest_framework import permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import User
from .serializers import NDCDRSTokenObtainPairSerializer, UserCreateSerializer, UserSerializer


class NDCDRSTokenObtainPairView(TokenObtainPairView):
    serializer_class = NDCDRSTokenObtainPairSerializer


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        # Admin/Director only — for every method, including read. This is
        # the employee directory (emails, phones, roles); it must not be
        # readable by an ordinary "User" or "Shift Incharge" account just
        # because they're logged in.
        return bool(
            request.user and request.user.is_authenticated
            and request.user.role in ('Admin', 'Director')
        )


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('id')
    permission_classes = [IsAdminRole]

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return UserCreateSerializer
        return UserSerializer
