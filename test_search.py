def test_search(tb):
    tb.open("https://demowebshop.tricentis.com/")
    page = tb.web.page()
    page.textbox(id="small-searchterms").input("laptop")
    page.button(value="Search").click()
    page.element(css="h2.product-title", index=1).verify("14.1-inch Laptop")
