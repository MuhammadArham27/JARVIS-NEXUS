"""Entry for a Windows one-directory PyInstaller build. Startup has no updater."""
import multiprocessing
if __name__=='__main__':
    multiprocessing.freeze_support()
    import uvicorn
    from backend.main import app as jarvis_app  # explicit import for PyInstaller analysis
    uvicorn.run(jarvis_app,host='127.0.0.1',port=8010,workers=1,access_log=False)
