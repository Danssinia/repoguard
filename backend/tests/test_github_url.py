import pytest

from app.github_url import parse_github_url


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/fastapi/fastapi",
        "https://github.com/fastapi/fastapi/",
        "https://github.com/fastapi/fastapi.git",
    ],
)
def test_accepts_valid_urls(url):
    assert parse_github_url(url) == ("fastapi", "fastapi")


@pytest.mark.parametrize(
    "url",
    [
        "",
        "http://github.com/fastapi/fastapi",
        "https://gitlab.com/fastapi/fastapi",
        "https://github.com.evil.com/a/b",
        "https://github.com@evil.com/a/b",
        "https://github.com/only-owner",
        "https://github.com/a/b/c",
        "https://github.com/a/..",
        "https://github.com/a/--upload-pack=evil",
        "https://github.com/a/b;rm -rf",
        "http://169.254.169.254/latest/meta-data",
    ],
)
def test_rejects_bad_urls(url):
    with pytest.raises(ValueError):
        parse_github_url(url)


def test_accepts_dots_in_name():
    assert parse_github_url("https://github.com/vercel/next.js") == (
        "vercel",
        "next.js",
    )


def test_parse_github_url_lowercases_owner_and_name():
    assert parse_github_url("https://github.com/FastAPI/FastAPI") == (
        "fastapi",
        "fastapi",
    )
