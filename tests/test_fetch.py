
from sahmati.fetch import find_privacy_link, html_to_text


def test_html_to_text_and_privacy_link():
    html = "<html><script>x=1</script><p>Hello</p><a href='/legal/privacy-policy'>Privacy Policy</a></html>"
    text, links = html_to_text(html)
    assert "Hello" in text and "x=1" not in text
    assert find_privacy_link("https://shop.in/", links) == "https://shop.in/legal/privacy-policy"
    assert find_privacy_link("https://shop.in/", [("/about", "About")]) is None
