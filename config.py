from pathlib import Path
import os, logging
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
load_dotenv(ROOT / '.env')
for folder in ['logs','reports','models','data']:
    Path(folder).mkdir(exist_ok=True)
logging.basicConfig(filename='logs/application.log', level=logging.INFO)
FEATURES = ['Time'] + [f'V{i}' for i in range(1,29)] + ['Amount']
SEED = 42
