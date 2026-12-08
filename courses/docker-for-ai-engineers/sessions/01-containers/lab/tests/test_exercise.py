import json
import pytest


@pytest.mark.smoke
def test_valid_question(exercise):
    assert exercise.parse_question(b'{"question":"What is Redis?"}') == "What is Redis?"


@pytest.mark.exercise
@pytest.mark.parametrize("value", [[],None,"question",3,{}, {"question":None},{"question":[]},{"question":0},{"question":""},{"question":"  "}])
def test_rejects_bad_shape_or_question(exercise,value):
    with pytest.raises(ValueError):
        exercise.parse_question(json.dumps(value).encode())


@pytest.mark.exercise
@pytest.mark.parametrize("body", [b'',b'not json',b'\xff',b'x'*4097])
def test_invalid_bytes_and_size(exercise,body):
    with pytest.raises(ValueError):
        exercise.parse_question(body)


@pytest.mark.exercise
def test_transport_byte_boundary(exercise):
    prefix=b'{"question":"'; suffix=b'"}'
    body=prefix+b'q'*(4096-len(prefix)-len(suffix))+suffix
    assert len(body)==4096 and exercise.parse_question(body).startswith('q')
    with pytest.raises(ValueError):
        exercise.parse_question(prefix+b'q'*(4097-len(prefix)-len(suffix))+suffix)


@pytest.mark.exercise
def test_unknown_fields_and_bytes_contract(exercise):
    assert exercise.parse_question(b'{"question":"Redis","extra":3}')=='Redis'
    with pytest.raises(ValueError):
        exercise.parse_question('{"question":"Redis"}')
