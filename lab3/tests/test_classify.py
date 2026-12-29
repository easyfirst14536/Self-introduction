"""实验 3：先用纸面算，再用本文件实测对账（本文件由你补充，可只保留骨架）"""
import pytest

from app.classify import classify_score


@pytest.mark.parametrize("score,expected", [(90, "A"), (89, "B"), (75, "B"), (74, "C"), (60, "C"), (59, "D")])
def test_boundaries(score, expected):
    assert classify_score(score) == expected


def test_retake_cap():
    assert classify_score(95, is_retake=True) == "B"


def test_appeal_upgrade():
    assert classify_score(50, has_appeal=True) == "C"


def test_invalid():
    with pytest.raises(ValueError):
        classify_score(101)


# 依据纸面三档覆盖与条件组合设计补测；原有 9 条保持不变。
@pytest.mark.parametrize(
    "score,is_retake,has_appeal,expected",
    [
        (90, True, True, "A"),    # BC-01：A 先封顶 B，再申诉回 A
        (95, True, True, "A"),    # BC-02：语句覆盖 100% 仍可能漏的“重修且申诉”组合
        (89, True, True, "A"),    # BC-03：B 不封顶，申诉升 A
        (89, False, True, "A"),   # P9：B 经申诉升 A
        (89, True, False, "B"),   # DC-07：is_retake 为真但 level 不是 A，节点10取假
        (90, False, True, "A"),   # SC-04：已是 A 不再上调，覆盖可行分支 32->35 的假出口
    ],
)
def test_coverage_supplement(score, is_retake, has_appeal, expected):
    assert classify_score(score, is_retake=is_retake, has_appeal=has_appeal) == expected


def test_negative_score_invalid():
    with pytest.raises(ValueError):
        classify_score(-1)
