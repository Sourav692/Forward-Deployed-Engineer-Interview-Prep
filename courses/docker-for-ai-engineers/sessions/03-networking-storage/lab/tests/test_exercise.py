import pytest


@pytest.mark.smoke
def test_checkpoint_imports_and_cache_contract(exercise):
    assert exercise.cache_key(" What is Redis? ") == exercise.cache_key("what is redis?")
    assert exercise.cache_key("Redis") != exercise.cache_key("PostgreSQL")


@pytest.mark.exercise
@pytest.mark.parametrize("service,host", [("postgres", "day3-postgres"), ("redis", "day3-redis")])
def test_container_dns_names(exercise, monkeypatch, service, host):
    monkeypatch.delenv("PGHOST", raising=False)
    monkeypatch.delenv("CACHE_HOST", raising=False)
    assert exercise.connection_hosts()[service] == host


@pytest.mark.exercise
def test_explicit_environment_override(exercise, monkeypatch):
    monkeypatch.setenv("PGHOST", "other-db")
    monkeypatch.setenv("CACHE_HOST", "other-cache")
    assert exercise.connection_hosts() == {"postgres": "other-db", "redis": "other-cache"}
