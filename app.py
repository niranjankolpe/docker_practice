from flask import Flask
import redis

app = Flask(__name__)
r = redis.Redis(host="redis", port=6379)   # "redis" = service name

@app.route("/")
def home():
    count = r.incr("hits")
    return f"This page seen {count} times.\n"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)