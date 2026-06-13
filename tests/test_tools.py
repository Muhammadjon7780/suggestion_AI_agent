"""Tools (Haversine va normalizatsiya) uchun unit testlar."""

import pytest
from app.agent.tools import (
    haversine_km,
    normalize_from_dict,
    normalize_from_gps,
    normalize_location,
)


class TestHaversine:
    def test_zero_distance(self):
        assert haversine_km(41.31, 69.24, 41.31, 69.24) == pytest.approx(0, abs=0.001)

    def test_toshkent_samarqand(self):
        # Toshkent va Samarqand orasidagi masofa ~270 km
        d = haversine_km(41.31, 69.24, 39.65, 66.97)
        assert 250 < d < 290

    def test_symmetric(self):
        d1 = haversine_km(41.31, 69.24, 39.65, 66.97)
        d2 = haversine_km(39.65, 66.97, 41.31, 69.24)
        assert d1 == pytest.approx(d2, abs=0.001)


class TestNormalizeDict:
    def test_exact_match(self):
        assert normalize_from_dict("toshkent") == (41.3111, 69.2797)

    def test_capitalized(self):
        assert normalize_from_dict("Toshkent") == (41.3111, 69.2797)

    def test_cyrillic(self):
        assert normalize_from_dict("Тошкент") == (41.3111, 69.2797)

    def test_with_suffix(self):
        # "Toshkent sh." ichida "toshkent" bor
        result = normalize_from_dict("Toshkent sh.")
        assert result == (41.3111, 69.2797)

    def test_unknown(self):
        assert normalize_from_dict("Paris") is None


class TestNormalizeGps:
    def test_comma_format(self):
        assert normalize_from_gps("41.31, 69.24") == (41.31, 69.24)

    def test_space_format(self):
        assert normalize_from_gps("41.31 69.24") == (41.31, 69.24)

    def test_with_text(self):
        assert normalize_from_gps("hozir 41.31, 69.24 da turibman") == (41.31, 69.24)

    def test_no_coord(self):
        assert normalize_from_gps("Toshkent") is None

    def test_out_of_range(self):
        # 200 darajadan ko'p — noto'g'ri
        assert normalize_from_gps("200.5, 300.0") is None


class TestNormalizeLocation:
    def test_gps_priority(self):
        # GPS bor — uni tanlash kerak
        assert normalize_location("41.31, 69.24") == (41.31, 69.24)

    def test_dict_fallback(self):
        # GPS yo'q, lug'atdan
        assert normalize_location("Buxoro") == (39.7681, 64.4556)

    def test_empty(self):
        assert normalize_location("") is None
        assert normalize_location(None) is None
