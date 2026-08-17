import redis

r = redis.Redis(host="redis", port=6379)

last_id = "0"      # start from beginning of the stream

while True:
    # block=0 means wait forever until something arrives
    resp = r.xread({"detections": last_id}, block=0, count=1)
    for stream_name, messages in resp:
        for msg_id, data in messages:
            last_id = msg_id
            obj = data[b"object"].decode()
            dist = int(data[b"distance_cm"].decode())
            if obj == "person" and dist < 100:
                print(f"ALERT: person too close ({dist}cm) -> STOP", flush=True)
            else:
                print(f"ok: {obj} at {dist}cm", flush=True)