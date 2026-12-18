from native.pages.bombadil import bombadil_page


def test_bombadil_page_has_fixture_hooks() -> None:
    html = str(bombadil_page())
    for hook in (
        "counter-value",
        "notifications",
        "name-input",
        "name-error",
        "submitted-name",
        "leak-bin",
        "counter-increment",
        "load-data",
    ):
        assert hook in html
