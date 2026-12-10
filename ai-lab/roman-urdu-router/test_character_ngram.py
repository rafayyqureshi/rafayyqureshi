import math
import unittest
from character_ngram import features, fit_characters, evaluate


class CharacterNgramTest(unittest.TestCase):
    def setUp(self):
        self.training = [
            {'label': 'refund', 'text': 'paisa wapas'},
            {'label': 'refund', 'text': 'refund amount'},
            {'label': 'delivery', 'text': 'parcel tracking'},
            {'label': 'delivery', 'text': 'courier shipment'},
        ]

    def test_boundary_features_and_case(self):
        self.assertEqual(list(features('AB')), ['^ab', 'ab$', '^ab$'])
        self.assertEqual(list(features('AB CD')), list(features('ab')) + list(features('cd')))

    def test_spelling_variant(self):
        result = fit_characters(self.training)('paisaa waapas')
        self.assertEqual(result['label'], 'refund')
        self.assertGreater(result['known_ngrams'], 0)
        self.assertTrue(math.isclose(sum(result['probabilities'].values()), 1.0))

    def test_unknown_text_uses_prior(self):
        model = fit_characters(self.training + [self.training[0]])
        result = model('zzzz')
        self.assertEqual(result['known_ngrams'], 0)
        self.assertEqual(result['label'], 'refund')
        self.assertAlmostEqual(result['probabilities']['refund'], 0.6)

    def test_empty_training_rejected(self):
        with self.assertRaises(ValueError):
            fit_characters([])
        with self.assertRaises(ValueError):
            fit_characters([{'label': 'x', 'text': '!'}])

    def test_deterministic_tie(self):
        self.assertEqual(fit_characters(self.training)('zzzz')['label'], 'delivery')
        self.assertEqual(fit_characters(list(reversed(self.training)))('zzzz')['label'], 'delivery')

    def test_evaluation_uses_same_examples(self):
        result = evaluate(self.training, [{'label': 'refund', 'text': 'paisa'}])
        self.assertEqual(result['test_tickets'], 1)
        for key in ('word_naive_bayes', 'character_naive_bayes'):
            self.assertEqual(sum(sum(row.values()) for row in result[key]['confusion'].values()), 1)
