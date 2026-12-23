"""Synthetic policy prototype. Not a production trust boundary."""
import hashlib
import unittest

def digest(payload):
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def eligible(a, trusted_reviews, revoked):
    required = {"id", "payload", "sha256", "source", "class", "risk", "review"}
    if not isinstance(a, dict) or not required <= a.keys():
        return False
    if not all(isinstance(a[k], str) and a[k] for k in required):
        return False
    return (a["sha256"] == digest(a["payload"])
            and a["class"] == "verified"
            and a["risk"] == "low"
            and (a["id"], a["sha256"], a["source"], a["review"]) in trusted_reviews
            and a["id"] not in revoked)

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.a = dict(id="fixture-1", payload="synthetic fixture", source="fixture-source",
                      **{"class":"verified"}, risk="low", review="fixture-review")
        self.a["sha256"] = digest(self.a["payload"])
        self.reviews = {(self.a["id"], self.a["sha256"], self.a["source"], self.a["review"])}
    def test_positive(self):
        self.assertTrue(eligible(self.a, self.reviews, set()))
    def test_mutations(self):
        for key, value in [("payload","tampered"), ("source","other"), ("class","synthetic"),
                           ("class","hypothesis"), ("risk","high"), ("review","unknown"),
                           ("id","other"), ("sha256","bad")]:
            with self.subTest(key=key,value=value):
                self.assertFalse(eligible(dict(self.a, **{key:value}), self.reviews, set()))
    def test_missing_fields(self):
        for key in self.a:
            self.assertFalse(eligible({k:v for k,v in self.a.items() if k != key}, self.reviews, set()))
    def test_revoked(self):
        self.assertFalse(eligible(self.a, self.reviews, {"fixture-1"}))
    def test_no_review(self):
        self.assertFalse(eligible(self.a, set(), set()))

if __name__ == "__main__":
    unittest.main()
