"""Views for stock search APIs and stock page."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import get_stock_snapshot


class StockDetailAPIView(APIView):
	"""Returns latest quote and historical chart data for a symbol."""

	permission_classes = [permissions.IsAuthenticated]

	def get(self, request, symbol):
		try:
			payload = get_stock_snapshot(symbol)
		except ValueError as exc:
			return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
		except Exception:  # noqa: BLE001
			return Response(
				{"detail": "Market data provider is temporarily unavailable. Please try again."},
				status=status.HTTP_502_BAD_GATEWAY,
			)
		return Response(payload)


class StockSearchPageView(LoginRequiredMixin, TemplateView):
	"""Stock search and charting page."""

	template_name = "stock_search.html"

# Create your views here.
