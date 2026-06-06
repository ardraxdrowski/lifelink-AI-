import json
import redis
from datetime import datetime
from typing import List, Dict, Optional
from config import settings

_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
MAX_HISTORY = 20
TTL = 60 * 60 * 24 * 30


def _key(phone: str):   return f"conv:{phone}"
def _meta(phone: str):  return f"conv_meta:{phone}"
def _state(phone: str): return f"state:{phone}"


def append_message(phone: str, role: str, content: str):
    key = _key(phone)
    _client.rpush(key, json.dumps({"role": role, "content": content, "ts": datetime.utcnow().isoformat()}))
    _client.ltrim(key, -MAX_HISTORY, -1)
    _client.expire(key, TTL)


def get_history(phone: str) -> List[Dict[str, str]]:
    return [{"role": m["role"], "content": m["content"]}
            for raw in _client.lrange(_key(phone), 0, -1)
            for m in [json.loads(raw)]]


def clear_history(phone: str):   _client.delete(_key(phone))

def set_user_meta(phone: str, data: Dict): _client.setex(_meta(phone), TTL, json.dumps(data))
def get_user_meta(phone: str) -> Optional[Dict]:
    raw = _client.get(_meta(phone))
    return json.loads(raw) if raw else None

def set_session_state(phone: str, state: Dict, ttl: int = 3600): _client.setex(_state(phone), ttl, json.dumps(state))
def get_session_state(phone: str) -> Optional[Dict]:
    raw = _client.get(_state(phone))
    return json.loads(raw) if raw else None
def clear_session_state(phone: str): _client.delete(_state(phone))