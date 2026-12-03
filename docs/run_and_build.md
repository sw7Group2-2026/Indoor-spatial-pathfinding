# Running with Docker

[← Back to project README](../README.md)

## Build and Run

Running this requires Docker Desktop, which you must have started before programming. Please download this before starting:
[Docker Desktop Download Link](https://www.docker.com/products/docker-desktop/). To read more about how this project uses docker, go to [Docker explanation](./docker_explanation.md)

Run the application:

```bash
docker compose up --build
```

This runs both the frontend application and the backend application. The first time you build it takes a really long time, so don't worry. Also upon startup the chroma db needs to load, so you must wait untill both servers have started untill going onto the frontend website. If the backend hasn't loaded yet, but the website is open just reload the website when the backend is up.

Once everything is running you can find the application on:

```bash
http://localhost:5173/
```

## Accessing through mobile device

To access the application through your mobile device it is important you run it on a network that isn't a protected one.

You can use a phone hotspot for this, for instance.

After this open a Command Terminal on your computer running the applications and type ipconfig.

Find the IPV4 and insert it into the following link.

```bash
YOUR-IPV4:5173
```

Put that link into a search engine on your phone and it should work.

For more info about how to run individual python files, please go to [Docker explanation](./docker_explanation.md).
