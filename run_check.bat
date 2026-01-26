@echo off
echo Starting check... > debug_log.txt
where python >> debug_log.txt
python check_status.py >> debug_log.txt 2>&1
echo Done. >> debug_log.txt
