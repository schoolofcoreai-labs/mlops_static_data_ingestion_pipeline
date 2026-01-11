import pandera.pandas as pa
from pandera.pandas import Column, Check

schema = pa.DataFrameSchema(
    {
        "event_time": Column(str, nullable=False),
        "user_id": Column(int, Check.ge(1)),
        "feature_num": Column(float, Check.in_range(0, 100)),
        "feature_cat": Column(str, Check.isin(["A", "B", "C"])),
        "label": Column(int, Check.isin([0, 1])),
    },
    strict=True,
)
