@echo off
echo Running verification... > verification_log.txt
python verify_setup.py >> verification_log.txt 2>&1
echo Done. >> verification_log.txt
