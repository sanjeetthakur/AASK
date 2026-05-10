from django.http import JsonResponse
from django.views import View

from accounts.models import UserProfile
from trading.models import Portfolio, StockTransaction

from .gemini_service import ask_gemini


class ChatbotAPIView(View):

    def post(self, request):

        if not request.user.is_authenticated:

            return JsonResponse({
                "reply": "Please login first."
            }, status=401)

        message = request.POST.get("message", "").strip()

        profile = UserProfile.objects.get(
            user=request.user
        )

        holdings = Portfolio.objects.filter(
            user=request.user
        )

        transactions = StockTransaction.objects.filter(
            user=request.user
        ).order_by("-timestamp")[:5]

        holdings_text = ""

        for holding in holdings:

            holdings_text += (
                f"{holding.stock_symbol} : "
                f"{holding.quantity} shares\n"
            )

        transaction_text = ""

        for tx in transactions:

            transaction_text += (
                f"{tx.type} "
                f"{tx.stock_symbol} "
                f"{tx.quantity} shares "
                f"at ₹{tx.price}\n"
            )

        prompt = f"""
You are AASK AI Assistant.

You are an intelligent stock market learning assistant.

User Wallet Balance:
{profile.balance}

User Holdings:
{holdings_text}

Recent Transactions:
{transaction_text}

User Question:
{message}

Rules:
- Give clear answers
- Help user learn stock market concepts
- Analyze portfolio if asked
- Keep answers concise
- Answer normally like ChatGPT
"""

        try:

            reply = ask_gemini(prompt)

        except Exception as e:

            print("\nGEMINI ERROR:\n")
            print(e)

            reply = (
                "Gemini AI is currently unavailable. "
                "Please check API key or quota."
            )

        return JsonResponse({
            "reply": reply
        })