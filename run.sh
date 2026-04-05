#! /bin/bash

source .venv/bin/activate
/Applications/Anki.app/Contents/MacOS/launcher &
python3 -m script
deactivate