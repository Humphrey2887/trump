@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Running model training...
python main.py

echo.
echo Starting web interface...
streamlit run app.py

