# Security

Please use [private vulnerability reporting](https://github.com/HypeRate/itgmania/security/advisories/new) for security issues. Include a reproducible description and affected versions, without personal device IDs, pulse histories, or unrelated credentials.

The application key in `addon/Modules/HypeRate/config.lua` is intentionally public and distributed with the client. Its presence is not an accidental secret leak. Do not commit any private/server credentials or personal game settings.

The optional local server binds only to loopback, serves an explicit file allowlist, and checks Host/Origin headers. Live connections use WSS to HypeRate. History is kept in memory and expires after 60 seconds.
