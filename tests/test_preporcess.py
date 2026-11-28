import pandas as pd
from src.preprocess import calculate_end_times, convert_to_time, select_csv

#TEST 1
def test_end_times():
    start_time = [convert_to_time("2010. 7. 21. 15. 0. 35.093")]
    duration = ["6436.141"]

    result = calculate_end_times(start_time, duration)

    expected = convert_to_time("2010. 07. 21. 16. 47. 51.234")

    assert result[0] == expected

#TEST 2
def test_csv():
    #We check first 3 iterations to see if it works correctly for all three processes
    data = pd.read_csv("../data/raw/metadata.csv")
    test_durations = []
    expected_durations = [6436.141, None, 10803.313]
    for i in range(3):
        select_csv(data, test_durations, i)

    assert test_durations == expected_durations