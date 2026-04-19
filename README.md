# Protectarr

This is a simple script to clean .exe and .scr torrents from transmission.

Using this script is inherently dangerous - use it at your own risk! It will delete torrents with the provided suffixes including the data on disk. No dry-run functionality is provided at this time - I highly recommend running it in a sandbox or separate instance to verify functionality as well as reading the very short code before you rely on it.

This script is not intended to provide antivirus functionality, only to simply clean up nuisance downloads.

## Principle of operation

By default, this script will poll transmission's torrent list every 60s and delete torrents with titles ending in `.exe` or `.scr`. Configure `PROTECTARR_SUFFIXES` to a comma separated list of suffixes to be deleted.

Only the torrent title is considered, not the contents. This is to avoid deleting valid torrents that contain both the desired data as well as programs that can be ignored, and because nuisance torrents aren't typically sophisticated enough to remove the malicious extension from the title. In the future, it might make sense to modify this script to also check download contents and delete downloads containing only malicious files - or ones that contain malicious files but don't also contain files of a desired type.

## Quick Start

Build the container:

```bash
docker build . -t protectarr
```

Run the container:

```yml
  protectarr:
    image: protectarr
    build: ./protectarr
    container_name: protectarr
    restart: unless-stopped
    environment:
      - TRANSMISSION_HOST=transmission
      - TRANSMISSION_PORT=9091
      - PROTECTARR_SUFFIXES=.exe,.scr
      - PROTECTARR_INTERVAL=60
    networks:
      - your-transmission-network
```
