# tests.py
import pytest
import main_solution as ms
import stupid_solution as ss
from unittest.mock import patch, mock_open
import asyncio

def test_stupid_heroes():
    assert ss.get_tallest_hero("Male", True)["id"] == 728
    assert ss.get_tallest_hero("Male", False)["id"] == 681
    assert ss.get_tallest_hero("Female", True)["id"] == 284
    assert ss.get_tallest_hero("Female", False)["id"] == 120

def test_main_heroes():
    assert ms.get_tallest_hero("Male", True)["id"] == 728
    assert ms.get_tallest_hero("Male", False)["id"] == 681
    assert ms.get_tallest_hero("Female", True)["id"] == 284
    assert ms.get_tallest_hero("Female", False)["id"] == 120

@pytest.mark.parametrize("sex, job", [
    (123, True),
    ("Male", "True"),
    (None, False),
    ("Female", 42),
])
def test_invalid_arguments(sex, job):
    assert ss.get_tallest_hero(sex, job) is None
    assert ms.get_tallest_hero(sex, job) is None


def test_main_solution_bug():
    result = ms.get_tallest_hero("Male", True)
    assert result is not None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])