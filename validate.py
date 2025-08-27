import pymongo
import websocket
import requests
from typing import Tuple, Optional

def validate_db(url: str) -> Tuple[bool, Optional[str]]:
    try:
        client = pymongo.MongoClient(url, serverSelectionTimeoutMS=2000)
        client.server_info()
        return True, None
    except Exception as e:
        return False, str(e)

def validate_ws(url: str) -> Tuple[bool, Optional[str]]:
    try:
        ws = websocket.WebSocket()
        ws.connect(url)
        ws.close()
        return True, None
    except Exception as e:
        return False, str(e)

def validate_vite(port: int = 3000) -> Tuple[bool, Optional[str]]:
    try:
        response = requests.get(f"http://localhost:{port}", timeout=5)
        response.raise_for_status()
        return True, None
    except requests.RequestException as e:
        return False, str(e)