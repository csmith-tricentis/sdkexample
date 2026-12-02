def test_hello_world(tb):
    tb.open("https://example.com/")
    page = tb.web.page()
    page.element(text="Example Domain").verify("Example Domain")
    page.link(text="Learn more").verify("Learn more")
    print("Hello, world!")
