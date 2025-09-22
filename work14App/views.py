from django.shortcuts import render

# Rest frameworks
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.urls import reverse
from rest_framework import status

# Generate auth token
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model
from django.contrib.sites.shortcuts import get_current_site

# Sending mail
from django.core.mail import send_mail, EmailMessage
from django.conf import settings
from django.template.loader import render_to_string
from django.contrib import messages

# Serilizers
from .serilizers import (
    UserRegistrationSerializer, UserLoginSearilizers,
    PasswordResetSerializer, SetNewPasswordSerilizer
    )

# User object
User = get_user_model()


#schema, drf spectacular
from drf_spectacular.utils import extend_schema

# # Now we can use class based views
# class Healthz(APIView):
#     def get(self,request):
#         return Response({'Status':'Ok'})

# @api_view(['GET'])
# def health_check(request):
#     return Response({'Welcome':'Testing restframework'}) 



# Now we can use class based views. . to confirm installations.
class Healthz(APIView):
    """class based view"""
    @extend_schema(
            tags=["Systems"],
            summary="Health Check",
            description="Basic liveness probe",
            responses={200:dict}
    )

    def get(self,request):
        return Response({'Status':'Ok'},status=status.HTTP_200_OK)
    
# To use function based view
@api_view(['GET'])
def health_check(request):
    """function based view"""
    return Response({'Welcome':'Testing restframework'}) 


@extend_schema(
        tags=["Authentication"],
        summary="Register a new user",
        description="Creates a new user account, sends verification email to what submitted email.",
        request=UserRegistrationSerializer,
        responses={
            status.HTTP_201_CREATED: {
                "description":"User created successfullly",
                "example":{
                    "detail": "User registered successfully. OTP sent to your email and phone for verification.",
                    "user_id": "a9e6b5c4-72a4b12-8c01-f19d2a3e4b5c"
                }
            },
            status.HTTP_400_BAD_REQUEST: {
                "description": "validation error",
                "example": {
                    "email": ["This field must be unique."],
                    "password2": ["Password fields didn't match."]
                }
            }
        }

)

@api_view(["POST"])
def register_page(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        

       # Generate token to be used for verification
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        domain = get_current_site(request)
        # verification_link = f"http://{domain}/activate/{uid}/{token}"
        verification_link = f"http://{domain}{reverse('activate',kwargs={'uid64':uid, "token": token})}"


        # Send mail
        subject = f"Hello {user.username}"
        html_message = render_to_string("verification_email.html",{"user":user, "verification":verification_link})
        try:
            email = EmailMessage(
                subject=subject,
                from_email=settings.EMAIL_HOST_USER,
                to=[user.email],
                body=html_message
            )

            email.content_subtype = "html"
            email.send()
            print('Email successfully sent')
            messages.success(request, "A verification email has been sent. Please check your inbox.")

        except Exception as e:
            print(f"Failed to send email: {e}")     
            messages.error(request, "Failed to send a message...")
            Response(
                {"error":"User created but email could not be sent",
                "details": str(e)},
                status = status.HTTP_500_INTERNAL_SERVER_ERROR
                ) 
        finally:
            return Response(
                {"message": "User registered successfully"},
                status = status.HTTP_201_CREATED
            )
    return Response(
        serializer.errors,
        status = status.HTTP_400_BAD_REQUEST
    )


# function to activate email
@api_view(['GET'])
def activate_account(request,ui64,token):
    try:
        uid = force_str(urlsafe_base64_decode(ui64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user,token):
        user.is_active = True
        user.save()
        messages.success(request,"Account Activated")
        return Response({"message": "Account activated successfully"}, status = status.HTTP_200_OK )
    else:
        messages.error("Activation Failed")
        return Response({"message": "Account activation failed"}, status = status.HTTP_400_BAD_REQUEST )


@api_view(["POST"])
@permission_classes([AllowAny])
def login_page(request):
    serializer = UserLoginSearilizers(data=request.data)
    if serializer.is_valid():
        return Response(serializer.validate_data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# password fixing
@api_view(["POST"])
@permission_classes([AllowAny])
def password_reset_request(request):
    serializer = PasswordResetSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        user = User.objects.get(email=email)

        # Generate token to be used for verification
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_link = request.build_absolute_uri(
            reverse("password-reset-confirm",kwargs={'uid64':uid, "token": token})
        )


        # Send mail
        subject = f"Hello {user.username}"
        html_message = render_to_string(
            "reset_password_email.html",
            {"user":user, "reset_link":reset_link})
        try:
            email = EmailMessage(
                subject=subject,
                from_email=settings.EMAIL_HOST_USER,
                to=[user.email],
                body=html_message
            )

            email.content_subtype = "html"
            email.send()
            print('Password Reset email successfully sent')
            messages.success(request, "A verification email has been sent. Please check your inbox.")

        except Exception as e:
            print(f"Failed to send email: {e}")     
            messages.error(request, "Failed to send a message...")
            Response(
                {"error":"User created but email could not be sent",
                "details": str(e)},
                status = status.HTTP_500_INTERNAL_SERVER_ERROR
                ) 
        finally:
            return Response({"message":"Password reset email sent"}, status=status.HTTP_200_OK)
    return Response(
       serializer.errors, status=status.HTTP_400_BAD_REQUEST
    )



# Trigger link sent to the email
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm(request, uid64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uid64))
        user = User.objects.get(pk=uid)

    except (TypeError,ValueError,OverflowError,User.DoesNotExist):
        User = None

    if User and default_token_generator.check_token(user, token):
        return Response(
            {"error":"invalid or expired token"},
            status=status.HTTP_400_BAD_REQUEST
        )   
    
    serializer = SetNewPasswordSerilizer(data=request.data)
    if serializer.is_valid():
        user.set_password(serializer.validated_data["password"])
        user.save()
        return Response(
            {"message": "Password reset successful."},
            status=status.HTTP_200_OK
        )
    return Response(
       serializer.errors, status=status.HTTP_400_BAD_REQUEST
    )











# # Create your views here.
# def index(request):
#     return render(request, "index.html")



# # Function to activate email
# from django.contrib.auth import get_user_model
# User = get_user_model()

# def activate_account(request,ui64,token):
#     try:
#         uid = force_str(urlsafe_base64_decode(ui64))
#         user = User.objects.get(pk=uid)
#     except (TypeError, ValueError, OverflowError, User.DoesNotExist):
#         user = None

#     if user and default_token_generator.check_token(user,token):
#         user.is_active = True
#         user.save()
#         messages.success(request,"Account Activated")
#         return redirect("login")
#     else:
#         messages.error("Activation Failed")
#         return redirect("register")


# # Login 
# def login_page(request):
#     if request.method == "POST":
#         form = CustomLoginForm(request,data=request.POST)
#         if form.is_valid():
#             username = form.cleaned_data.get("username")
#             password = form.cleaned_data.get("password")
#             user = authenticate(username=username, password=password)
#             if user is not None:
#                 login(request,user)
#                 messages.success(request, f"Welcome back, {username}!")
#                 return redirect("index") 
#             else:
#                 messages.error(request, "Invalid username or password.")
#         else:
#             messages.warning(request, "Invalid username or password.")

#     else:
#         form = CustomLoginForm()

#     return render(request, "login.html",{"form":form})

# # Logout
# def logout_page(request):
#     logout(request)
#     return redirect("index")
