from django.test import TestCase

from .services import _build_symbol_candidates


class StockServiceSymbolTests(TestCase):
	"""Unit tests for symbol normalization and fallback candidate strategy."""

	def test_candidates_include_global_and_indian_exchanges(self):
		self.assertEqual(
			_build_symbol_candidates("aapl"),
			["AAPL.NS", "AAPL.BO", "AAPL"],
		)

	def test_candidates_keep_explicit_exchange_symbol(self):
		self.assertEqual(_build_symbol_candidates("INFY.NS"), ["INFY.NS"])

	def test_candidates_handle_suffix_without_dot(self):
		self.assertEqual(_build_symbol_candidates("INFYNS"), ["INFY.NS", "INFYNS"])
