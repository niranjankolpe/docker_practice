# Docker Compose Sample Project

A tiny project to learn Docker Compose by feeling it work.

It runs two containers together: a **Flask web app** and a **Redis** store. Open the page in your browser, refresh it, and watch a visit counter climb. Redis holds the count; Flask just displays it.

## What's inside

| File | What it does |
|------|--------------|
| `app.py` | The Flask web app. Counts page visits. |
| `requirements.txt` | Python packages the app needs (Flask, redis). |
| `Dockerfile` | Recipe to build the `web` container image. |
| `docker-compose.yml` | Defines both containers and ties them together. |

## How to run it

Make sure Docker Desktop is open and running, then:

```
docker compose up --build
```

Open your browser at `http://localhost:5000` and refresh a few times. The number goes up.

To stop:

```
docker compose down
```

## How it works

### 1. Two separate computers, kind of

Each container is like its own tiny isolated computer with its own OS bits and its own network identity. You have two: `web` (your Flask app) and `redis`. They're on the same machine physically, but Docker walls them off from each other.

### 2. Compose builds a private network for them

When you run `up`, Compose quietly creates a virtual network and drops both containers onto it. It also sets up a tiny name system: inside this network, the name `redis` resolves to the redis container's address. That's why your code says `host="redis"` and it just works. No IP addresses to hardcode. Compose plays phonebook.

### 3. The `web` container starts the app

Its Dockerfile ends with `CMD ["python", "app.py"]`, so when the container boots, it runs that. Flask starts listening on port 5000 *inside* the container.

### 4. The port mapping is a tunnel to the outside

Inside the container, Flask is on port 5000. But your browser can't see inside the container by default. The line `"5000:5000"` punches a hole: "anything hitting port 5000 on my machine, forward it into the container's port 5000." Left number = your machine, right = inside the container. That's why `localhost:5000` in your browser reaches Flask.

### 5. You hit the page

- Browser asks your machine for `localhost:5000`.
- Port mapping forwards it into the `web` container.
- Flask matches the URL `/` to its `home()` function.
- `home()` runs `r.incr("hits")`.

### 6. That `incr` crosses the network

The line `r = redis.Redis(host="redis", port=6379)` creates a client. When you call `incr`, it opens a connection over the private Compose network to the `redis` container on port 6379 (Redis's standard port). It sends a small command meaning "take the number stored under key `hits`, add 1, give it back."

### 7. Redis does the counting, not Flask

Redis holds `hits` in its RAM. It increments the number safely (even if many requests come at once, no two get the same number) and returns the new value. Flask never stores the count itself. Flask is forgetful by design; every request is a blank slate. Redis is the memory.

### 8. Flask sends the number back as a webpage

`home()` returns the string, Flask wraps it in a response, and it travels back out the port tunnel to your browser. You see the number. Refresh = repeat = number climbs.

## The two big lessons

- **Service discovery by name.** You never wrote an IP address anywhere. `redis` works as a hostname because Compose's built-in DNS resolves service names. Change nothing in code, run on a different machine, still works.

- **Separation of app and state.** Kill and rebuild the `web` container and the count survives, because it lives in the `redis` container, untouched. The app and its memory are decoupled. This is the whole philosophy of containers: keep the app stateless, and let state live elsewhere.

## One honest caveat

The count lives in Redis's RAM. Running `docker compose down` removes the redis container, and the number resets. To make it truly survive, you'd attach a volume to redis so it saves snapshots to disk. This demo skips that on purpose to keep things small.

## How to shut it down

Stop and remove the containers:
docker compose down

Run this from your project folder. It stops both containers, removes them, and deletes the private network Compose made. The count resets (Redis RAM is gone). Your built image stays on disk.

To just pause without removing: if you launched with `up` and it's holding your terminal, press `Ctrl+C`. That stops the containers but leaves them around. Restart later with `docker compose up`, no rebuild needed.

For a full cleanup that also removes the built image:
docker compose down --rmi local

Next `docker compose up` will rebuild from scratch.