import os
import time
import logging
from transmission_rpc import Client

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("Protectarr")

def get_env_config():
    """Loads configuration from environment variables."""
    return {
        "host": os.getenv("TRANSMISSION_HOST", "localhost"),
        "port": int(os.getenv("TRANSMISSION_PORT", "9091")),
        "username": os.getenv("TRANSMISSION_USER", None),
        "password": os.getenv("TRANSMISSION_PASS", None),
        # Split comma separated suffixes into tuple
        "suffixes": tuple(
            s.strip().lower()
            for s in os.getenv("PROTECTARR_SUFFIXES", ".exe,.scr").split(",")
            if s.strip()
        ),
        "interval": int(os.getenv("PROTECTARR_INTERVAL", "60")),
    }

def monitor_loop():
    config = get_env_config()
    logger.info(f"Initializing monitor on {config['host']}:{config['port']}")
    logger.info(f"Monitoring for suffixes: {config['suffixes']}")
    logger.info(f"Polling interval: {config['interval']}s")

    client = None

    while True:
        try:
            # Initialize or Re-initialize client if connection lost
            if client is None:
                client = Client(
                    host=config["host"],
                    port=config["port"],
                    username=config["username"],
                    password=config["password"]
                )

            # Get all torrents from the session
            torrents = client.get_torrents()

            ids_to_remove = []
            for torrent in torrents:
                # Only name is checked
                torrent_name = torrent.name.lower()

                if torrent_name.endswith(config["suffixes"]):
                    logger.warning(f"Found malicious pattern: '{torrent.name}' (ID: {torrent.id})")
                    ids_to_remove.append(torrent.id)

            if ids_to_remove:
                # Delete torrent and data
                client.remove_torrent(ids=ids_to_remove, delete_data=True)
                logger.info(f"Successfully removed {len(ids_to_remove)} torrent(s) from session.")

        except Exception as e:
            logger.error(f"An error occurred: {e}")
            # Reset client to force a reconnection attempt on next loop
            client = None
            time.sleep(10) # Wait before retrying after a failure

        time.sleep(config["interval"])

if __name__ == "__main__":
    try:
        monitor_loop()
    except KeyboardInterrupt:
        logger.info("Monitor stopped by user.")
