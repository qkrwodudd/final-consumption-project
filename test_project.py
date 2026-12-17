import main
import config

설정 = config.DOMAINS["소비기록"]


def 기록(금액, 분류="쇼핑"):
    return {
        "날짜": "2026-03-01",
        "분류": 분류,
        "금액": 금액
    }


def test_normal():
    남김, 버림 = main.정제([기록("15000")], 설정)
    assert 남김 == [("2026-03-01", "쇼핑", 15000)]
    assert sum(버림.values()) == 0


def test_empty_value():
    남김, 버림 = main.정제([기록(""), 기록(" ")], 설정)
    assert len(남김) == 0
    assert 버림["수치가 비어 있음"] == 2


def test_invalid_number():
    남김, 버림 = main.정제([기록("abc")], 설정)
    assert len(남김) == 0
    assert 버림["숫자가 아님"] == 1


def test_boundary():
    남김, 버림 = main.정제(
        [기록("0"), 기록("500000")], 설정
    )
    assert len(남김) == 2
    assert sum(버림.values()) == 0


def test_out_of_range():
    남김, 버림 = main.정제(
        [기록("-1"), 기록("500001")], 설정
    )
    assert len(남김) == 0
    assert 버림["범위 밖"] == 2


def test_category_strip():
    남김, 버림 = main.정제(
        [기록("1000", " 쇼핑 ")], 설정
    )
    assert 남김[0][1] == "쇼핑"


def test_comma_amount():
    남김, 버림 = main.정제(
        [기록("10,000"), 기록("12,34")], 설정
    )
    assert len(남김) == 1
    assert 남김[0][2] == 10000
    assert 버림["숫자가 아님"] == 1


def test_empty_data():
    남김, 버림 = main.정제([], 설정)
    assert 남김 == []
    assert sum(버림.values()) == 0