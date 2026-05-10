"""Views for AI-powered educational stock analysis."""

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import analyze_stock_trend


class AIAnalysisAPIView(APIView):
	"""Returns trend analysis generated from recent market data."""

	def get(self, request, symbol):
		try:
			payload = analyze_stock_trend(symbol)
		except ValueError as exc:
			return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
		return Response(payload)

# Create your views here.
