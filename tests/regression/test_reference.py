"""Baseline regression cases, synthetic teaching model; not an agronomic model."""
import unittest
from model import reference, generate, FEATURES

class ReferenceTests(unittest.TestCase):
    def test_thresholds(self):
        for m,t,want in [(34,29,1),(35,29,0),(36,29,0),(44,30,1),(45,30,0),(46,30,0),(40,29,0),(40,30,1),(20,24,1),(60,32,0),(40,34,1)]:
            with self.subTest(m=m,t=t):
                self.assertEqual(reference(m,t),want)
    def test_generated_data(self):
        df=generate(160,14)
        self.assertEqual(len(df),160)
        self.assertTrue(df.moisture.between(5,95).all())
        self.assertTrue(df.temperature.between(15,40).all())
        self.assertTrue(df.pump.isin([0,1]).all())
        self.assertEqual(list(df.columns),FEATURES+['pump'])
    def test_independent_split(self):
        train=generate(160,14).drop_duplicates(FEATURES)
        test=generate(500,71).drop_duplicates(FEATURES).merge(train[FEATURES],on=FEATURES,how='left',indicator=True).query('_merge=="left_only"').head(100)
        self.assertEqual(len(test),100)
        self.assertTrue(set(map(tuple,train[FEATURES].values)).isdisjoint(set(map(tuple,test[FEATURES].values))))
if __name__=="__main__":unittest.main()
