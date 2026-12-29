import copy, unittest, xml.etree.ElementTree as ET
from release_projection import project,rss
P={"categories":[{"id":"discovery"}],"additional_tags":["amplifiers"]}
R={"id":"r1","title":"A & B","summary":"Scoped result","public_url":"https://example.org/a","source_url":"https://example.org/source","source_revision":"pin","approved_by":"reviewer","published_at":"2026-12-20T00:00:00Z","rights":"cleared","public_safe":True,"publication_status":"approved_public","evidence_scope":"finite fixture","category":"discovery","tags":["amplifiers"]}
class Tests(unittest.TestCase):
    def test_approved(self):
        out=project({"records":[R]},P)
        self.assertEqual(len(out),1)
        self.assertNotIn("approved_by",out[0])
        self.assertEqual(ET.fromstring(rss(out,"amplifiers","https://example.org")).find("channel/item/title").text,"A & B")
        self.assertIsNone(ET.fromstring(rss(out,"other","https://example.org")).find("channel/item"))
    def test_unapproved(self):
        self.assertEqual(project({"records":[dict(R,publication_status="internal_review")]},P),[])
    def test_missing_rights(self):
        with self.assertRaises(ValueError): project({"records":[dict(R,rights="unknown")]},P)
    def test_duplicate(self):
        with self.assertRaises(ValueError): project({"records":[R,R]},P)
    def test_missing_provenance(self):
        with self.assertRaises(ValueError): project({"records":[dict(R,source_revision="")]},P)
    def test_private(self):
        with self.assertRaises(ValueError): project({"records":[dict(R,public_safe=False)]},P)
if __name__=="__main__":unittest.main()
