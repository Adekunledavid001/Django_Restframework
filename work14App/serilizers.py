from rest_framework import serializers
from . import models
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

{
    "email": "Nefang@email.com",
    "username": "Nefang",
    "password1": "motor123",
    "password2": "motor123"
}

{
    "email": 'meme@email.com',
    'username': 'me_user',
    'password1': 'meme12',
    'password2': 'meme12'
}


class UserRegistrationSerializer(serializers.ModelSerializer):
    password1 = serializers.CharField(write_only=True, required=True, style={'input-type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input-type': 'password'})


    class Meta:
        model = models.CustomUser
        fields = ("id","email","username","password1","password2")


    # def post()
    def validate(self,data):
        """Validate passwords"""

        if data['password1'] != data['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return data
    
    def create(self,validated_data):
        """create a user"""

        validated_data.pop("password2")
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data['username'],
            password=validated_data['password1'],
        )

        user.is_active = False # Email verification is required
        user.save()
        return user



 
    
class UserLoginSearilizers(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField()


    def validate(self, data):
        email = data.get("email")
        password = data.get("password")
        user = authenticate(username=email, password=password)
        if not User:
            raise serializers.ValidationError("Invalid Credential")
        if not user.is_active:
            raise serializers.ValidationError("Account is not active. Please verify your email")
        
        # Generate a unique JWT for user
        refresh = RefreshToken.for_user(user)
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email
            }
        }
    
# RESET PASSWORD
class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()
 
    def validate_email(self,value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("No accounts found with the email.")
        return value
    

# NEW PASSWORD
# for the react guys to be able to see your work, you must write a documentation
class SetNewPasswordSerilizer(serializers.Serializer):
    password1 = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True, min_length=6)

    def validate_email(self,data):
        """validate passwords"""
        if data['password1'] != data['password2']:
            raise serializers.ValidationError({"password":"password fields didn't match"})
        return data