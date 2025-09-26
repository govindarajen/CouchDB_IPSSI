# RUN API

uvicorn py_scripts.main_api:app --reload --port 8000

# RUN FRONT STREAMLIT

streamlit run frontend_app.py