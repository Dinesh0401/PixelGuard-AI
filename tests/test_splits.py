import pytest
from pixelguard.splits import partition,group_calibrate


def test_partition():
    groups=[str(i) for i in range(52)]
    result=partition(groups)
    assert sum(map(len,result.values()))==52
    assert len(set().union(*map(set,result.values())))==52
    assert result==partition(reversed(groups))


def test_group_maximum():
    rows=[("a",.8,True),("a",.8,False),("b",.1,False)]
    assert group_calibrate(rows,.5)==pytest.approx(.8)
    assert group_calibrate(rows,.1)==1.0
    with pytest.raises(ValueError):
        group_calibrate([])
