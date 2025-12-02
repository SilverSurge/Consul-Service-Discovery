from contextlib import asynccontextmanager
from fastapi import FastAPI
from logging import log
import os 
import requests
import time 
import uvicorn

# get environment variables
SERVICE_NAME = os.getenv("SERVICE_NAME", "python-fastapi")
SERVICE_ID = os.getenv("SERVICE_ID", f"{SERVICE_NAME}-{os.getenv('HOSTNAME')}")
CONSUL_HOST = os.getenv("CONSUL_HOST", "consul-server")
CONSUL_PORT = os.getenv("CONSUL_PORT", "8500")
SERVICE_PORT = int(os.getenv("SERVICE_PORT", "8000"))
CONTAINER_IP = os.getenv("CONTAINER_IP", "127.0.0.1")   # will be replaced by docker internal ip

# create fast-api app
app = FastAPI()

# simple ping route
@app.get("/ping")
async def ping():
    return {"ping": "pong"}

# helper function to register service with consul
def register_service_with_consul():
    registration_url = f"http://{CONSUL_HOST}:{CONSUL_PORT}/v1/agent/service/register"
    service_registration = {
        "ID": SERVICE_ID,
        "Name": SERVICE_NAME,
        "Tags": ["fastapi", "python"],
        "Address": CONTAINER_IP, # This needs to be the container's IP accessible from Consul
        "Port": SERVICE_PORT,
        "Check": {
            "HTTP": f"http://{CONTAINER_IP}:{SERVICE_PORT}/ping",
            "Interval": "10s",
            "Timeout": "1s",
            "DeregisterCriticalServiceAfter": "1m"
        }
    }
    try:
        response = requests.put(registration_url, json=service_registration)
        response.raise_for_status()
        print(f"service '{SERVICE_ID}' registered with consul successfully")
    except requests.exceptions.RequestException as e:
        print(f"failed to register service '{SERVICE_ID}' with consul: {e}")

# register on startup (depricated)
@app.on_event("startup")
async def startup_event():
    
    time.sleep(5)   # give consul a moment to startup
    global CONTAINER_IP
    CONTAINER_IP = os.getenv("HOSTNAME", "127.0.0.1")
    register_service_with_consul()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=SERVICE_PORT)