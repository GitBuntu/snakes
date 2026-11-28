import logging
import requests
from ssl import SSLSocket
from typing import Optional
from urllib.parse import urlsplit

logger = logging.getLogger(__name__)

# TLS and header auditor

# Check site's certificate expiration date
def check_certificate_expiration(url):
    try:
        parsed_url = urlsplit(url)
        if parsed_url.scheme.lower() != "https" or parsed_url.hostname is None:
            raise ValueError("URL must be an HTTPS URL with a hostname")

        with requests.get(url, timeout=5, stream=True) as response:
            connection = getattr(response.raw, "connection", None)
            tls_socket: Optional[SSLSocket] = getattr(connection, "sock", None)
            if tls_socket is None:
                raise requests.RequestException(
                    "Unable to access the TLS connection"
                )
            certificate = tls_socket.getpeercert()

        expiration_date = certificate.get("notAfter")
        if expiration_date is None:
            raise ValueError("Certificate does not include an expiration date")
        return expiration_date
    except (requests.RequestException, OSError, ValueError) as e:
        logger.error("Error checking certificate expiration for %s: %s", url, e)
        return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    url = input("Enter the URL to check certificate expiration: ")
    expiration_date = check_certificate_expiration(url)
    if expiration_date is not None:
        logger.info("Certificate for %s expires on: %s", url, expiration_date)
