import datetime as dt
import importlib.util
import sys
import unittest
from collections import Counter
from pathlib import Path

# The script's name has a hyphen, so it can't be imported with a plain "import".
path = Path(__file__).resolve().parent.parent / "plan-generator.py"
spec = importlib.util.spec_from_file_location("plan_generator", path)
pg = importlib.util.module_from_spec(spec)
sys.modules["plan_generator"] = pg
spec.loader.exec_module(pg)

START = dt.date(2026, 10, 25)
EXAM = dt.date(2026, 11, 10)
FRIDAY = 4


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.settings = pg.Settings(START, 30, 4, dt.time(9, 0), rest_days={FRIDAY})
        self.courses = [pg.Course("math", 3), pg.Course("physics", 2, EXAM)]
        self.plan = pg.build_plan(self.courses, self.settings)

    def test_four_sessions_on_every_study_day(self):
        per_day = Counter(x.date for x in self.plan)
        self.assertEqual(set(per_day.values()), {4})
        self.assertEqual(len(per_day), 26)

    def test_rest_day_is_free(self):
        self.assertNotIn(FRIDAY, {x.date.weekday() for x in self.plan})

    def test_course_leaves_the_plan_on_exam_day(self):
        self.assertTrue(all(x.date < EXAM for x in self.plan if x.course == "physics"))

    def test_exam_course_gets_more_weight_before_the_exam(self):
        physics = self.courses[1]
        self.assertEqual(pg.course_weight(physics, START), 2)
        self.assertEqual(pg.course_weight(physics, EXAM - dt.timedelta(days=1)), 6)

    def test_time_is_split_by_units(self):
        courses = [pg.Course("a", 3), pg.Course("b", 1)]
        count = Counter(x.course for x in pg.build_plan(courses, self.settings))
        self.assertEqual(count["a"], 3 * count["b"])

    def test_readme_example_totals(self):
        minutes = Counter()
        for x in self.plan:
            minutes[x.course] += self.settings.session_min
        self.assertEqual(pg.fmt_minutes(minutes["math"]), "60h 50m")
        self.assertEqual(pg.fmt_minutes(minutes["physics"]), "25h 50m")


if __name__ == "__main__":
    unittest.main()
