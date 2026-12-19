import pytest
from app.core import validate_url

def test_rejects_non_http():
    with pytest.raises(ValueError): validate_url("file:///etc/passwd")

def test_rejects_localhost():
    with pytest.raises(ValueError): validate_url("http://localhost:8000")

def test_rejects_missing_host():
    with pytest.raises(ValueError): validate_url("https:///missing")
