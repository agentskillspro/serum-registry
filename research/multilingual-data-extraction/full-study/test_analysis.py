import unittest
from analyze import compare,bootstrap,spearman
from capture import jobs
class TestAnalysis(unittest.TestCase):
    def test_grid(self):
        j=jobs()
        self.assertEqual(len(j),56)
        self.assertEqual(len(set((l,i) for l,i,*_ in j)),56)
        for l,i,p,messages,h in j:
            self.assertNotIn('expected_output',messages[-1])
            self.assertEqual(messages[-1]['role'],'user')
    def test_rank(self):
        self.assertEqual(compare([1,2,3],[3,2,1])['reversals'],3)
        self.assertAlmostEqual(spearman([1,2,3],[3,2,1]),-1)
        self.assertIsNone(spearman([1,1,1],[1,2,3]))
        self.assertEqual(compare([1,1,2],[1,2,3])['tied_pairs_either'],1)
    def test_constant_bootstrap(self):
        self.assertEqual(bootstrap([4]*14),[4,4])
if __name__=='__main__':unittest.main()
