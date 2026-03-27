from core.natural_sort import natural_sort_key


def test_natural_sort_orders_numeric_suffixes_like_people_expect():
    names = ["10-file", "2-file", "1-file"]

    assert sorted(names, key=natural_sort_key) == ["1-file", "2-file", "10-file"]
