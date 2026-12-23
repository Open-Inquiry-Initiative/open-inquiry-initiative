import unittest
from lineage import eligible, fingerprint

class Tests(unittest.TestCase):
    def setUp(self):
        self.g = {n: dict(id=n, parents=p, risk='low', **{'class':'verified'}) for n,p in [('a',[]),('b',['a']),('c',['b']),('d',[])]}
        self.approve()
    def approve(self):
        self.r = {n:fingerprint(a) for n,a in self.g.items()}
    def test_valid(self):
        self.assertTrue(eligible('c',self.g,self.r,set()))
    def test_revocation(self):
        for n in ('a','b','c'):
            self.assertFalse(eligible(n,self.g,self.r,{'a'}))
        self.assertTrue(eligible('d',self.g,self.r,{'a'}))
    def test_cycle(self):
        self.g['a']['parents']=['c']; self.approve()
        self.assertFalse(eligible('c',self.g,self.r,set()))
    def test_missing(self):
        del self.g['a']
        self.assertFalse(eligible('c',self.g,self.r,set()))
    def test_metadata(self):
        self.g['b']['parents']=[]
        self.assertFalse(eligible('c',self.g,self.r,set()))
    def test_unapproved(self):
        del self.r['b']
        self.assertFalse(eligible('c',self.g,self.r,set()))
