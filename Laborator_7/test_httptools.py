"""
Teste unitare complete pentru trusa de unelte HTTP (httptools.py si main.py)
Autor: Istrati Ion, Grupa SI-262
Rulare: python test_httptools.py
"""

from datetime import timedelta
from unittest.mock import MagicMock, patch
import requests

import httptools
import main as main_module


def _mock_response(
    status_code=200,
    json_data=None,
    url="https://httpbin.org/get",
    headers=None,
    history=None,
    elapsed_sec=0.31,
):
    resp = MagicMock()
    resp.status_code = status_code
    resp.url = url
    resp.headers = headers or {"Content-Type": "application/json"}
    resp.history = history or []
    resp.elapsed = timedelta(seconds=elapsed_sec)
    resp.json.return_value = json_data if json_data is not None else {}

    def _raise_for_status():
        if 400 <= status_code < 600:
            raise requests.HTTPError(f"{status_code} Error")

    resp.raise_for_status.side_effect = _raise_for_status
    return resp


def test_partea_1_parametri():
    with patch("httptools.requests.get") as mock_get:
        mock_get.return_value = _mock_response(
            json_data={"args": {"q": "hello world & co"}},
            url="https://httpbin.org/get?q=hello+world+%26+co",
        )
        assert httptools.search({"q": "hello world & co"}) == {"q": "hello world & co"}
        assert httptools.search_url({"q": "hello world & co"}) == "https://httpbin.org/get?q=hello+world+%26+co"


def test_partea_2_anteturi():
    with patch("httptools.requests.get") as mock_get:
        mock_get.return_value = _mock_response(json_data={"headers": {"User-Agent": "MyBot/1.0"}})
        assert httptools.fetch_with_agent("MyBot/1.0") == "MyBot/1.0"

        mock_get.return_value = _mock_response(json_data={"headers": {"User-Agent": "python-requests/2.32.3"}})
        assert httptools.default_agent() == "python-requests/2.32.3"


def test_partea_3_post():
    with patch("httptools.requests.post") as mock_post:
        payload = {"name": "Ana", "age": 19, "tags": ["a", "b"]}
        mock_post.return_value = _mock_response(json_data={"json": payload})
        assert httptools.post_json(payload) == payload

        form_data = {"user": "ana", "city": "Bălţi"}
        mock_post.return_value = _mock_response(json_data={"form": form_data})
        assert httptools.post_form(form_data) == form_data


def test_partea_4_status():
    with patch("httptools.requests.get") as mock_get:
        mock_get.return_value = _mock_response(status_code=200)
        assert httptools.describe_status(200) == "succes"
        assert httptools.is_ok(204) is True

        mock_get.return_value = _mock_response(status_code=404)
        assert httptools.describe_status(404) == "eroare client"
        assert httptools.is_ok(404) is False

        mock_get.return_value = _mock_response(status_code=503)
        assert httptools.describe_status(503) == "eroare server"
        assert httptools.is_ok(500) is False


def test_partea_5_redirectionari():
    with patch("httptools.requests.get") as mock_get:
        mock_get.return_value = _mock_response(
            url="https://httpbin.org/get",
            history=[MagicMock(), MagicMock(), MagicMock()],
        )
        assert httptools.count_redirects(3) == 3
        assert httptools.final_url(3) == "https://httpbin.org/get"

        mock_get.return_value = _mock_response(
            status_code=302,
            headers={"Location": "/relative-redirect/2"},
        )
        assert httptools.first_hop(3) == "/relative-redirect/2"


def test_partea_6_sesiuni_cookie():
    with patch("httptools.requests.Session") as mock_sess_cls:
        sess_inst = MagicMock()
        sess_inst.get.return_value = _mock_response(json_data={"cookies": {"theme": "dark"}})
        mock_sess_cls.return_value = sess_inst
        assert httptools.cookie_demo("theme", "dark") == {"theme": "dark"}

    with patch("httptools.requests.get") as mock_get:
        mock_get.return_value = _mock_response(json_data={"cookies": {}})
        assert httptools.no_session_demo("theme", "dark") == {}


def test_partea_7_report_si_main():
    def fake_get(url, timeout=3):
        if url.endswith("/get"):
            return _mock_response(status_code=200, url="https://httpbin.org/get", elapsed_sec=0.31)
        if url.endswith("/redirect/2"):
            return _mock_response(
                status_code=200,
                url="https://httpbin.org/get",
                history=[MagicMock(), MagicMock()],
                elapsed_sec=0.55,
            )
        if url.endswith("/delay/1"):
            return _mock_response(status_code=200, url="https://httpbin.org/delay/1", elapsed_sec=1.04)
        if url.endswith("/status/404"):
            return _mock_response(status_code=404, url="https://httpbin.org/status/404", elapsed_sec=0.22)
        if url.endswith("/delay/5"):
            raise requests.Timeout("Read timed out")
        return _mock_response()

    with patch("httptools.requests.get", side_effect=fake_get):
        r_ok = httptools.report("/get")
        assert r_ok == {
            "status": 200,
            "final_url": "https://httpbin.org/get",
            "redirects": 0,
            "seconds": 0.31,
            "content_type": "application/json",
        }
        r_fail = httptools.report("/delay/5")
        assert r_fail["status"] is None
        assert "Timeout" in r_fail["error"]

        main_module.main()


def test_partea_8_bonus_auth():
    with patch("httptools.requests.get") as mock_get:
        mock_get.return_value = _mock_response(status_code=200)
        assert httptools.check_login("admin", "secret") is True

        mock_get.return_value = _mock_response(status_code=401)
        assert httptools.check_login("admin", "greşit") is False


if __name__ == "__main__":
    test_partea_1_parametri()
    test_partea_2_anteturi()
    test_partea_3_post()
    test_partea_4_status()
    test_partea_5_redirectionari()
    test_partea_6_sesiuni_cookie()
    test_partea_7_report_si_main()
    test_partea_8_bonus_auth()
    print("Toate cele 8 suite de teste (Partile 1-8) au trecut cu succes!")
