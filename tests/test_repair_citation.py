"""Offline citation regressions using the existing disposable search and L4 fixtures."""
import contextlib
import io
import json
import unittest

if __package__:
    from . import test_l4_overlap as ov, test_literature_review as lit
else:
    import test_l4_overlap as ov
    import test_literature_review as lit

flow = ov.flow
review = lit.review


class SearchLinks(unittest.TestCase):
    def setUp(self):
        self.f = lit.LiteratureTests()
        self.addCleanup(self.f.doCleanups)
        self.f.setUp()

    def test_unrelated_hit_reopens_only_mismatched_review_and_archives_old_pair(self):
        f = self.f
        unrelated = list(f.items)
        row = f.relevant()
        f.items[:] = unrelated
        f.write_report()
        row.update(search_id=unrelated[0]["doi"], search_title=unrelated[0]["title"],
                   snapshot=review.snapshot(f.d, f.p))
        with self.assertRaisesRegex(ValueError, "source_link"):
            f.invoke(row)
        # Restore a pre-change pair with matching historical bytes, no new fields.
        f.output.write_text(json.dumps(row))
        f.receipt.write_text(json.dumps(review.receipt(f.d, f.p)))
        pair = [f.output.read_bytes(), f.receipt.read_bytes()]
        self.assertEqual(review.status(f.d, f.p), "PENDING")
        self.assertEqual(lit.autopilot.plan(f.p, {}, preview=True)[0], "literature-review")
        self.assertTrue(lit.ar._preflight(lit.ar.load_reg(), f.p, "speedtest"))
        self.assertEqual([f.output.read_bytes(), f.receipt.read_bytes()], pair)
        f.invoke(dict(row, verdict="WAIT"))
        archived, = (f.d / "history" / "literature").iterdir()
        self.assertEqual([(archived / path.name).read_bytes() for path in [f.output, f.receipt]], pair)

    def test_old_identifier_match_and_documented_alternate_text(self):
        f = self.f
        row = f.relevant()
        self.assertEqual(review.validate(f.d, f.p, row), "RELEVANT")
        locator = "https://arxiv.org/abs/0000.00000v2"
        other = dict(row, primary_source="Synthetic alternate source " + locator)
        link = dict(search_id=row["search_id"], primary_locator=locator, relation="RELATED_WORK",
                    search_location="Question 4 on page 12",
                    basis="The question requires arbitrary part sizes, the second source treats equal sizes.")
        for wrong in (dict(search_id=f.items[0]["doi"]), dict(primary_locator="10.0000/other"),
                      dict(basis=""), dict(search_location=""), dict(search_location="Not located"),
                      dict(search_location="Abstract, p. 1")):
            with self.assertRaises((ValueError, lit.jsonschema.ValidationError)):
                review.validate(f.d, f.p, dict(other, source_link=dict(link, **wrong)))
        for relation in ("SAME_WORK", "RELATED_WORK"):
            self.assertEqual(review.validate(f.d, f.p, dict(other,
                source_link=dict(link, relation=relation))), "RELEVANT")
        f.invoke(dict(other, source_link=link))
        self.assertEqual(review.status(f.d, f.p), "RELEVANT")

    def test_sici_doi_keeps_article_and_suffix(self):
        f = self.f
        row = f.relevant()
        doi = "10.1002/1098-2418(200009)17:2<117::aid-rsa3>3.0.co;2-9"
        f.items[-1]["doi"] = doi
        f.write_report()
        row.update(search_id=doi, snapshot=review.snapshot(f.d, f.p))
        escaped = doi.replace("<", "%3C").replace(">", "%3E")
        for text in ("DOI " + doi + "。附注", "DOI " + doi + ", cited above",
                     "<https://doi.org/" + doi.upper() + ">", "https://dx.doi.org/" + escaped,
                     "(https://doi.org/" + doi + ")."):
            with self.subTest(text=text):
                self.assertEqual(review.locators(text), {doi})
                self.assertEqual(review.validate(f.d, f.p, dict(row, primary_source=text)), "RELEVANT")
        for other in (doi.split("<")[0], doi.replace("117", "118"), doi.replace("rsa3", "rsa4"),
                      doi[:-1], doi + "a", doi.replace(">", ""), "https://example.org/" + doi):
            with self.subTest(other=other), self.assertRaisesRegex(ValueError, "source_link"):
                review.validate(f.d, f.p, dict(row, primary_source=other))

    def test_angle_wrapped_identifiers_remain_separate(self):
        self.assertEqual(review.locators("<https://doi.org/10.0000/a><10.0000/b>"),
                         {"10.0000/a", "10.0000/b"})

    def test_arxiv_hit_aliases_preserve_revision(self):
        f = self.f
        row = f.relevant(arxiv=True)
        for url in ("https://doi.org/10.48550/arXiv.0000.00000v1",
                    "https://arxiv.org/pdf/0000.00000v1.pdf#page=4"):
            self.assertEqual(review.validate(f.d, f.p, dict(row, primary_source=url)), "RELEVANT")
        with self.assertRaisesRegex(ValueError, "source_link"):
            review.validate(f.d, f.p, dict(row, primary_source=row["primary_source"].replace("v1", "v2")))


class CitationLocations(unittest.TestCase):
    def setUp(self):
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.f = ov.Overlap()
        self.addCleanup(self.f.doCleanups)
        self.f.setUp()
        self.f.topic()

    def source(self, loc, **fields):
        return dict(ov.opinion(self.f.original)["sources"][0], location=loc, **fields)

    def test_identical_requirement_for_four_forms(self):
        wanted = "https://arxiv.org/abs/0000.00000v2"
        for text in ("arXiv:0000.00000v2", wanted, "http://arxiv.org/pdf/0000.00000v2.pdf",
                     "10.48550/arXiv.0000.00000v2", "https://doi.org/10.48550/arXiv.0000.00000v2"):
            self.assertEqual(flow._named_leads({"overlap": "See " + text + "."}), {wanted})
        self.assertNotEqual(flow._locator(wanted), flow._locator(wanted[:-1] + "1"))

    def test_missing_preprint_blocks_trial_then_matching_version_releases_ordinary_only(self):
        f = self.f
        (f.d / "l4_evidence.md").write_text("Alternative source arXiv:0000.00000v2.")
        f.partial()
        self.assertEqual(f.respond()["status"], "HOLD")
        self.assertFalse(flow.topic_ok(f.p))
        first = self.source("Theorem 1, p. 2", version="v1")
        other = dict(first, locator="https://arxiv.org/abs/0000.00000v2", version="v2")
        f.followup("literature", sources=[first, other])
        self.assertTrue(flow.topic_ok(f.p))
        self.assertEqual(flow.track(f.p), "L3")

    def test_missing_preprint_prevents_correction(self):
        f = self.f
        f.partial(novelty_reviewed=False, overlap="Check arXiv:0000.00000v2.")
        f.followup("literature", sources=[self.source("Equation (1), p. 3", version="v1")])
        self.assertFalse(flow.topic_ok(f.p))
        self.assertEqual(flow.plan(f.p, "speedtest")[0], "park-l4")

    def test_page_and_abstract_rejected_for_overlap_and_initial_followup(self):
        f = self.f
        f.partial()
        for loc in ("Theorem 1", "Abstract, Theorem 1, p. 1", "Theorem 1, p. 0", "第3节 定理1"):
            report = ov.opinion(f.original, sources=[self.source(loc)])
            self.assertEqual(ov.overlap.assess(f.original, f.card, report)["status"], "HOLD")
        f.respond(sources=[self.source("Theorem 1")])
        path = f.followup("literature", sources=[self.source("Abstract, Theorem 1, p. 1", version="v1")])
        self.assertEqual(json.loads(path.read_bytes())["verdict"], "WAIT")
        self.assertFalse(flow.topic_ok(f.p))

    def test_chinese_section_is_not_page_and_legacy_receipt_is_preserved(self):
        f = self.f
        f.partial(novelty_reviewed=False)
        first = f.followup("literature", sources=[self.source("p. 3, Equation (1.2)", version="v1")])
        old = first.read_bytes()
        second = f.followup("literature", sources=[self.source("第3节 公式 (1.2)", version="v1")])
        saved = json.loads(second.read_bytes())
        self.assertEqual(saved["verdict"], "WAIT")
        self.assertFalse(flow.topic_ok(f.p))
        self.assertTrue(review.body_location("第3页 公式 (1.2)"))
        saved.pop("citation_version")
        saved["verdict"] = "DISTINCT"
        second.write_text(json.dumps(saved))
        legacy = second.read_bytes()
        self.assertFalse(flow.topic_ok(f.p))
        self.assertEqual([first.read_bytes(), second.read_bytes()], [old, legacy])
        saved["sha256"] = "changed"
        second.write_text(json.dumps(saved))
        with self.assertRaisesRegex(ValueError, "receipt"):
            flow.topic_ok(f.p)

    def test_legacy_overlap_readable_but_not_accepted_without_page(self):
        f = self.f
        f.partial()
        f.respond(sources=[self.source("Theorem 1")])
        saved = json.loads(f.path.read_bytes())
        saved.pop("citation_version")
        saved["decision"].update(status="PASS", reasons=[])
        f.path.write_text(json.dumps(saved))
        raw = f.path.read_bytes()
        self.assertEqual(flow.cached(f.p, "topic")["status"], "HOLD")
        self.assertEqual(flow.plan(f.p, "speedtest")[0], "l4-literature")
        self.assertEqual(f.path.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
