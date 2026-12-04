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

## Using GPS on mobile device with cloudflare tunnels
Using precise location on phones requires https connection, which can be difficult without proper certificates. Therefore we can run it through cloudflare using cloudflare https tunnels. Similar to how gradio.live works. If you are trying to run it this way first you must run.

```bash
docker compose up --build
```

After this you can access the website like normal, but if you want to setup the tunnel connection. Run
this in a separate terminal. In here you must insert your own mail or a mail used for work:

TEMPORARY WORKING LINK INSERTED. This must be replaced ASAP but is temporary used for testing.

```bash
docker run --rm -it cloudflare/cloudflared:latest tunnel --url http://host.docker.internal:5173 --http-host-header localhost
```

This starts up the tunnel. If all goes well you should see at almost the very beginning of the startup a few links. You must click the protected tunnel link which starts with https. EXAMPLE LINK DO NOT USE:

https://fee-walls-bon-families.trycloudflare.com

The link you get must be opened on your phone, the link is different every time so DO NOT use the link above. Insert the one you got when starting the tunnel. When you enter this link on your phone you will be prompted to send a code which you will get on your mail which you can then insert and then you have access to a secure connection through your phone. This is now setup with GPS and uses your current location if you enable it. The location resets everytime you reset the webpage.