import redis, time, random

r = redis.Redis(host="redis", port=6379)

objects = ["person", "forklift", "box", "pallet"]

while True:
    event = {
        "object": random.choice(objects),
        "distance_cm": str(random.randint(20, 300)),
    }
    r.xadd("detections", event)          # append to the stream
    print(f"published: {event}", flush=True)
    time.sleep(2)