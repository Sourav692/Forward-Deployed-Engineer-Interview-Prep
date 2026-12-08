from pathlib import Path
import pytest
import yaml

@pytest.mark.smoke
def test_cache_checkpoint(exercise):
    assert exercise.cache_key(" Redis ")==exercise.cache_key("redis")

@pytest.mark.exercise
def test_service_environment(exercise,monkeypatch):
    monkeypatch.setenv("PGHOST","postgres");monkeypatch.setenv("CACHE_HOST","redis")
    assert exercise.connection_hosts()=={"postgres":"postgres","redis":"redis"}

@pytest.mark.exercise
@pytest.mark.parametrize("value",[-1,11,float("nan"),float("inf"),True,"2"])
def test_bounded_delay(exercise,value):
    with pytest.raises(ValueError):exercise.delay_seconds(value)

@pytest.mark.exercise
@pytest.mark.parametrize("value",[0,2,10])
def test_valid_delay(exercise,value):
    assert exercise.delay_seconds(value)==value

@pytest.mark.exercise
def test_selected_compose_policy(exercise):
    api=yaml.safe_load((Path(exercise.__file__).parent/"compose.yaml").read_text())["services"]["api"]
    assert api["environment"]["PGHOST"]=="postgres"
    assert all(item["condition"]=="service_healthy" for item in api["depends_on"].values())
    assert "/ready" in api["healthcheck"]["test"][-1]
