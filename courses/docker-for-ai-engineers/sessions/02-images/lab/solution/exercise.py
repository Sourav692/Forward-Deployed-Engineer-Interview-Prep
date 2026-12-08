"""Select a Uvicorn import target and listening interface."""

def launch_spec():
    return {"module": 'app.main:app', "host": '0.0.0.0', "port": 8000}
