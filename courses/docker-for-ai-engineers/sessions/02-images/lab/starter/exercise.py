"""Select a Uvicorn import target and listening interface."""

def launch_spec():
    return {"module": 'app/main.py', "host": '127.0.0.1', "port": 8000}
