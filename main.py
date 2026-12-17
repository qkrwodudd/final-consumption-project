
# -*- coding: utf-8 -*-
"""기록 CSV를 읽어 분류별로 분석하는 프로그램."""

import csv
import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []

    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)

    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""

    남김 = []
    버림 = {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 0
    }

    for 행 in 행들:
        분류 = (행[설정["분류열"]] or "").strip()
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            # 수면기록의 시간 구간 처리
            if 설정["이름"] == "수면기록" and "~" in 원값:
                시작, 종료 = 원값.split("~")

                시작시, 시작분 = map(int, 시작.split(":"))
                종료시, 종료분 = map(int, 종료.split(":"))

                # 올바른 시각인지 확인
                if not (
                    0 <= 시작시 < 24
                    and 0 <= 종료시 < 24
                    and 0 <= 시작분 < 60
                    and 0 <= 종료분 < 60
                ):
                    raise ValueError("잘못된 시각")

                # 시각을 분 단위로 변환
                시작시간 = 시작시 * 60 + 시작분
                종료시간 = 종료시 * 60 + 종료분

                # 자정을 넘어가는 경우 처리
                if 종료시간 < 시작시간:
                    종료시간 += 24 * 60

                # 분을 시간 단위로 변환
                값 = (종료시간 - 시작시간) / 60

            elif 설정["단위"] == "원" and "," in 원값:
                금액문자 = 원값.strip()
                값 = int(금액문자.replace(",", ""))

                if 금액문자 != format(값, ","):
                    raise ValueError("잘못된 쉼표 위치")

            else:
                값 = int(원값)

        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        # 최댓값과 같은 값도 포함
        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 집계하기(남김):
    """분류별 합계, 건수, 최댓값을 한 번에 계산한다."""

    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1
        최대[분류] = max(최대.get(분류, 값), 값)

    return 합계, 건수, 최대


def 분석하고_출력하기(남김, 설정):
    """집계 결과와 전체 평균을 출력한다."""

    단위 = 설정["단위"]
    합계, 건수, 최대 = 집계하기(남김)

    print()
    print("[분류별 합계]")

    for 분류 in sorted(합계, key=lambda k: -합계[k]):
        print("  %-12s %10s %s" % (
            분류, format(합계[분류], ","), 단위
        ))

    print()
    print("[분류별 건수]")

    for 분류 in sorted(건수, key=lambda k: -건수[k]):
        print("  %-12s %10s 건" % (
            분류, format(건수[분류], ",")
        ))

    print()
    print("[분류별 최댓값]")

    for 분류 in sorted(최대, key=lambda k: -최대[k]):
        print("  %-12s %10s %s" % (
            분류, format(최대[분류], ","), 단위
        ))

    print()

    if len(남김) > 0:
        전체합 = sum(값 for 날짜, 분류, 값 in 남김)
        print("전체 평균: %.1f %s" % (
            전체합 / len(남김), 단위
        ))
    else:
        print("전체 평균: 분석할 행이 없습니다")

def 결과_저장하기(남김, 설정, 경로="분석결과.csv"):
    """분류별 소비 분석 결과를 CSV 파일로 저장한다."""

    합계, 건수, 최대 = 집계하기(남김)
    단위 = 설정["단위"]

    with open(경로, "w", encoding="utf-8-sig",
              newline="") as 파일:

        작성기 = csv.writer(파일)

        작성기.writerow([
            "분류",
            f"합계({단위})",
            "건수",
            f"최댓값({단위})"
        ])

        for 분류 in sorted(합계, key=lambda k: -합계[k]):
            작성기.writerow([
                분류,
                합계[분류],
                건수[분류],
                최대[분류]
            ])

    return 경로


def main():
    설정 = config.설정()

    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])

    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)

    print("분석할 행 수: %d" % len(남김))

    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join(
            "%s %d" % (k, v)
            for k, v in 버림.items()
        )
    ))

    분석하고_출력하기(남김, 설정)

    저장경로 = 결과_저장하기(남김, 설정)
    print(f"분석 결과 저장: {저장경로}")


if __name__ == "__main__":
    main()