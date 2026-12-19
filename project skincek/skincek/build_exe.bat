@echo off
REM ==== Klik dua kali di Windows untuk membuat dist\SkinCek.exe ====
python -m pip install -r requirements.txt
python -m pip install pyaudio
python tools\make_lottie.py
python tools\generate_assets.py
pyinstaller --noconsole --onefile --name SkinCek --icon assets\icon.ico --add-data "assets;assets" --collect-all rlottie_python --collect-all speech_recognition --hidden-import pymysql main.py
echo.
echo Selesai! File aplikasi: dist\SkinCek.exe
pause
