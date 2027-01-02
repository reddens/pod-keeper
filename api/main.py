from fastapi import Depends, FastAPI
from kubernetes import client, config

NAMESPACE = "pod-keeper"
LABEL_SELECTOR = "app=keeper-web"


app = FastAPI()

def get_core_api():
    config.load_kube_config()
    return client.CoreV1Api()

@app.get("/api/pods")
def list_pods(api=Depends(get_core_api)):
    result = api.list_namespaced_pod(NAMESPACE, label_selector=LABEL_SELECTOR)
    pods = []
    for pod in result.items:
        status = pod.status.phase
        if(pod.metadata.deletion_timestamp is not None):
            status = "Terminating"
        pods.append({"name": pod.metadata.name, "status": status})
    return pods

@app.delete("/api/pods/{name}")
def delete_pod(name: str, api=Depends(get_core_api)):
    api.delete_namespaced_pid(name, NAMESPACE)


@app.get("/api/health")
def health():
    return {"status": "ok"}