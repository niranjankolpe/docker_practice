import redis

r = redis.Redis(host="redis", port=6379)

GROUP = "safety"
CONSUMER = "core-1"

# create the group if it doesn't exist yet
try:
    r.xgroup_create("detections", GROUP, id="0", mkstream=True)
except redis.exceptions.ResponseError:
    pass   # group already exists, fine

while True:
    # ">" means: give me new events never delivered to this group
    resp = r.xreadgroup(GROUP, CONSUMER, {"detections": ">"}, block=0, count=1)
    for stream_name, messages in resp:
        for msg_id, data in messages:
            obj = data[b"object"].decode()
            dist = int(data[b"distance_cm"].decode())
            if obj == "person" and dist < 100:
                print(f"ALERT: person too close ({dist}cm) -> STOP", flush=True)
            else:
                print(f"ok: {obj} at {dist}cm", flush=True)
            r.xack("detections", GROUP, msg_id)   # mark as done