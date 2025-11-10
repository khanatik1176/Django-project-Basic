from rest_framework import viewsets, generics, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.views import APIView
from rest_framework import status
from .models import User
from .serializers import UserSerializer, RegisterSerializer, LoginSerializer
from roles.models import Role


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer

class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


class AdminUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def ban(self, request, pk=None):
        user = self.get_object()
        user.is_banned = True
        user.save()
        return Response({'status': f'{user.username} banned successfully'})

    # Unban a user
    @action(detail=True, methods=['post'])
    def unban(self, request, pk=None):
        user = self.get_object()
        user.is_banned = False
        user.save()
        return Response({'status': f'{user.username} unbanned successfully'})
    
    @action(detail=False, methods=['post'])
    def generate(self, request, pk=None):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data)
    
    @action(detail=True, methods=['patch'])
    def update_role(self, request, pk=None):
        user = self.get_object()
        new_role = request.data.get('role')
        if not new_role:
            return Response({'error': 'role is required'}, status=status.HTTP_400_BAD_REQUEST)

        role_obj, _ = Role.objects.get_or_create(name=new_role)
        user.role = role_obj
        user.save()
        return Response({'status': f'Role of {user.username} updated to {new_role}'})