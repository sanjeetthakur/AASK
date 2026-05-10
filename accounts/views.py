"""Views for authentication pages and account API."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views import View
from django.views.generic import TemplateView
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import UserProfile
from .serializers import RegisterSerializer, UserProfileSerializer


class RegisterAPIView(APIView):
	"""Public API endpoint to register a user account."""

	permission_classes = [permissions.AllowAny]

	def post(self, request):
		serializer = RegisterSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		user = serializer.save()
		profile = UserProfile.objects.get(user=user)
		return Response(
			{
				"message": "User registered successfully",
				"user": serializer.data,
				"profile": UserProfileSerializer(profile).data,
			},
			status=status.HTTP_201_CREATED,
		)


class ProfileAPIView(APIView):
	"""Returns current logged-in user's virtual account profile."""

	def get(self, request):
		profile = UserProfile.objects.get(user=request.user)
		return Response(UserProfileSerializer(profile).data)


class RegisterPageView(View):
	"""Template page for browser-based user registration."""

	def get(self, request):
		if request.user.is_authenticated:
			return redirect("dashboard")
		return render(request, "registration/register.html", {"form": UserCreationForm()})

	def post(self, request):
		form = UserCreationForm(request.POST)
		if form.is_valid():
			user = form.save()
			login(request, user)
			messages.success(request, "Welcome to AASK! Your virtual balance is ready.")
			return redirect("dashboard")
		return render(request, "registration/register.html", {"form": form})


class DashboardView(LoginRequiredMixin, TemplateView):
	"""Main dashboard for logged-in users."""

	template_name = "dashboard.html"

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context["profile"] = UserProfile.objects.get(user=self.request.user)
		return context

# Create your views here.
