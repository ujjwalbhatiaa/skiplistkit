import random
import unittest

from skiplistkit import SkipList


class SkipListTests(unittest.TestCase):
    def test_insert_get_overwrite(self):
        s = SkipList(seed=1)
        s[3] = "c"
        s[1] = "a"
        s[3] = "C"
        self.assertEqual(len(s), 2)
        self.assertEqual(s[3], "C")
        self.assertEqual(s.get(9, "none"), "none")
        self.assertIn(1, s)
        self.assertNotIn(2, s)

    def test_delete(self):
        s = SkipList(seed=2)
        for k in range(10):
            s[k] = k
        del s[4]
        self.assertNotIn(4, s)
        self.assertEqual(len(s), 9)
        with self.assertRaises(KeyError):
            del s[4]
        with self.assertRaises(KeyError):
            s[4]

    def test_ordered_iteration_matches_sorted(self):
        rng = random.Random(7)
        keys = rng.sample(range(1000), 200)
        s = SkipList(seed=3)
        for k in keys:
            s[k] = k * 2
        self.assertEqual(list(s), sorted(keys))
        self.assertEqual([v for _, v in s.items()], [k * 2 for k in sorted(keys)])

    def test_range_floor_ceiling(self):
        s = SkipList(seed=4)
        for k in (10, 20, 30, 40):
            s[k] = str(k)
        self.assertEqual([k for k, _ in s.range(15, 40)], [20, 30])
        self.assertEqual(s.ceiling(25), (30, "30"))
        self.assertEqual(s.ceiling(41), None)
        self.assertEqual(s.floor(25), (20, "20"))
        self.assertEqual(s.floor(30), (30, "30"))
        self.assertEqual(s.floor(5), None)

    def test_random_ops_against_dict(self):
        rng = random.Random(11)
        s, ref = SkipList(seed=5), {}
        for _ in range(3000):
            k = rng.randrange(200)
            if rng.random() < 0.6:
                s[k] = ref[k] = rng.random()
            elif k in ref:
                del s[k]
                del ref[k]
        self.assertEqual(len(s), len(ref))
        self.assertEqual(list(s.items()), sorted(ref.items()))

    def test_bad_p(self):
        with self.assertRaises(ValueError):
            SkipList(p=1.5)


if __name__ == "__main__":
    unittest.main()
