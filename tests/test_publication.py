"""Publication checks must not accept Windows case-insensitive or private paths."""
import unittest
from scripts.validate_publication import anchors,destinations,resolve

class PublicationTests(unittest.TestCase):
    def test_exact_case_and_committed_paths(self):
        paths={'README.md','reports/Study.md','assets/figure.png'}
        read=lambda p:b'# Findings\n\n## Same\n## Same\n'
        self.assertIsNone(resolve('README.md','reports/Study.md#findings',paths,read))
        self.assertIn('capitalization',resolve('README.md','reports/study.md',paths,read))
        self.assertIn('missing',resolve('README.md','private.csv',paths,read))
        self.assertIn('anchor',resolve('README.md','reports/Study.md#Findings',paths,read))
        self.assertIsNone(resolve('reports/Study.md','../assets/figure.png',paths,read))

    def test_references_html_images_and_fenced_examples(self):
        text='[Data][d]\n![Plot](figures/a.png)\n[d]: data.csv\n<a href="other.md">Link</a>\n```md\n[Example](absent.md)\n```\n'
        found=list(destinations(text))
        self.assertCountEqual(found,['data.csv','figures/a.png','other.md'])
        self.assertEqual(anchors('# A heading\n## Repeat\n## Repeat'),{'a-heading','repeat','repeat-1'})

if __name__=='__main__':unittest.main()
