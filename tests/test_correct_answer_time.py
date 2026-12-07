"""The time per correct answer on the progress page."""
import app as app_module


def test_time_per_correct_answer_averages_only_the_right_ones():
    results = [{"is_correct": True, "time_taken": 10}, {"is_correct": False, "time_taken": 30},
               {"is_correct": True, "time_taken": 15}]
    assert app_module.correct_answer_seconds(results) == 12.5
    assert app_module.correct_answer_seconds([{"is_correct": False, "time_taken": 9}]) is None
    assert app_module.correct_answer_seconds(None) is None
