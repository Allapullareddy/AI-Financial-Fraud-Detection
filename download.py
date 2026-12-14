import hashlib
from urllib.request import urlretrieve
from config import Path

path=Path('data/creditcard.csv')
tmp=path.with_suffix('.part')
print('Downloading 151 MB from the TensorFlow tutorial mirror...')
urlretrieve('https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv',tmp)
if hashlib.sha256(tmp.read_bytes()).hexdigest()!='76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89':
    raise ValueError('Checksum mismatch. Existing dataset preserved.')
tmp.replace(path)
print('Verified',path)
