"""Start the actual FastAPI app with hardware stubs in a disposable test process."""
import os

from jarvis.test_isolation import install

install()
import uvicorn

if __name__=="__main__":
    uvicorn.run("backend.main:app",host="127.0.0.1",port=int(os.environ["JARVIS_TEST_PORT"]),
                access_log=False,log_level="warning")
