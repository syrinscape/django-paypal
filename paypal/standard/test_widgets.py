from __future__ import unicode_literals

from unittest import TestCase

from six.moves.html_parser import HTMLParser

from paypal.standard.widgets import ReservedValueHiddenInput


class InputParser(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "input":
            self.attrs = dict(attrs)


def input_attrs(html):
    parser = InputParser()
    parser.feed(str(html))
    return parser.attrs


class ReservedHiddenInputTests(TestCase):
    def test_reserved_return_name_survives_form_field_name(self):
        widget = ReservedValueHiddenInput(attrs={"name": "return"})
        attrs = input_attrs(widget.render("return_url", "/complete/"))
        self.assertEqual(attrs["name"], "return")
        self.assertEqual(attrs["type"], "hidden")
        self.assertEqual(attrs["value"], "/complete/")

    def test_render_attributes_override_persistent_attributes(self):
        widget = ReservedValueHiddenInput(attrs={"name": "return", "id": "stored"})
        attrs = input_attrs(widget.render("return_url", "value", attrs={
            "name": "custom-return", "id": "rendered", "type": "text",
        }))
        self.assertEqual(attrs["name"], "custom-return")
        self.assertEqual(attrs["id"], "rendered")
        self.assertEqual(attrs["type"], "text")

    def test_values_and_attributes_are_escaped(self):
        value = '/complete/?a="quoted"&b=<tag>'
        title = 'A "quote" & <tag>'
        widget = ReservedValueHiddenInput(attrs={"name": "return", "title": title})
        html = str(widget.render("return_url", value))
        attrs = input_attrs(html)
        self.assertEqual(attrs["value"], value)
        self.assertEqual(attrs["title"], title)
        self.assertIn("&quot;", html)
        self.assertIn("&amp;", html)
        self.assertIn("&lt;tag&gt;", html)

    def test_render_preserves_both_attribute_dictionaries(self):
        persistent = {"name": "return", "id": "stored"}
        supplied = {"id": "rendered", "title": "title"}
        widget = ReservedValueHiddenInput(attrs=persistent)
        widget.render("return_url", "value", attrs=supplied)
        self.assertEqual(widget.attrs, persistent)
        self.assertEqual(supplied, {"id": "rendered", "title": "title"})
