import unittest

from ui_theme import theme_css


class ThemeTest(unittest.TestCase):
    def test_layout_uses_one_light_palette(self) -> None:
        css = theme_css()
        self.assertIn(".st-key-analysis_panel", css)
        self.assertIn("background: #F4F6F8", css)
        self.assertIn("background: #FFFFFF", css)
        self.assertIn(".demo-notice", css)
        self.assertIn('[data-testid="stSelectbox"] .react-aria-ComboBox', css)
        self.assertIn("border: 1px solid #D4D4D8 !important", css)
        self.assertIn("border-color: #155EEF !important", css)
        self.assertIn('[role="listbox"]', css)
        self.assertNotIn("var(--", css)
        self.assertNotIn("stBaseButton", css)


if __name__ == "__main__":
    unittest.main()
