import unittest
from second_read import evaluate, pairs


class SecondReadTest(unittest.TestCase):
    def test_blind_inputs(self):
        seen = []
        def classify(source, draft):
            seen.append((source, draft))
            return 'neutral'
        results = evaluate(classify)
        expected = [(s, d) for s, good, bad in pairs() for d in (good, bad)]
        self.assertCountEqual(seen, expected)
        self.assertEqual(len(set(seen)), 28)
        self.assertEqual(sum(correct for _, correct, _ in results), 14)

    def test_unknown_label(self):
        with self.assertRaises(ValueError):
            evaluate(lambda source, draft: 'LABEL_0')

    def test_balanced_pairs(self):
        for source, good, bad in pairs():
            self.assertTrue(source and good and bad)
            self.assertNotEqual(good, bad)

    def test_scoring(self):
        from score_second_read import score
        log = ''.join(f'CHECK04 {i} {j} entailment\n' for i in range(14) for j in (0, 1))
        self.assertEqual(len(list(score(log))), 28)
        for incomplete in ['', log + log, log.replace('entailment','unexpected')]:
            with self.assertRaises(ValueError):
                list(score(incomplete))

    def test_publisher_name(self):
        from score_second_read import standalone
        self.assertEqual(standalone('Version2 nævner 8,8 millioner'), {'8,8'})

    def test_name_in_context(self):
        from score_second_read import new_names
        self.assertEqual(new_names('Micah Jones', 'Michael Jones arbejder'), {'michael'})
        self.assertFalse(new_names('NASA: Micah Jones', 'NASA omtaler Micah Jones'))
